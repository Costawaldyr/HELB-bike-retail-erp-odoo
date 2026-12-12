from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models, Command
from odoo.exceptions import UserError, ValidationError


class BikeLeasingContract(models.Model):
    _name = "bike.leasing.contract"
    _description = "Bicycle Leasing Contract"
    _inherit = ["mail.thread"]
    _order = "id desc"

    # ---------------------------------------------------------
    # 1. Identité du contrat
    # ---------------------------------------------------------
    name = fields.Char(
        string="Reference", required=True, readonly=True, copy=False, default="/",
    )
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related="company_id.currency_id")
    partner_id = fields.Many2one(
        "res.partner", string="Company", required=True, tracking=True,
        domain=[("is_company", "=", True)],
        help="Leasing is reserved to business customers.",
    )
    partner_vat = fields.Char(related="partner_id.vat", string="VAT Number")
    fiscal_position_id = fields.Many2one(
        "account.fiscal.position", string="Tax Regime",
        compute="_compute_fiscal_position_id",
        help="Chosen automatically by Odoo from the company's country and VAT number.",
    )

    # ---------------------------------------------------------
    # 2. Vélo loué
    # ---------------------------------------------------------
    lot_id = fields.Many2one(
        "stock.lot", string="Bicycle Serial Number", required=True, tracking=True,
        domain=[("bike_usage", "!=", "rental")],
    )
    product_id = fields.Many2one(related="lot_id.product_id", string="Bicycle")

    # ---------------------------------------------------------
    # 3. Conditions financières
    # ---------------------------------------------------------
    start_date = fields.Date(required=True, default=fields.Date.context_today)
    duration_months = fields.Integer(string="Duration (months)", required=True, default=36)
    end_date = fields.Date(compute="_compute_end_date")
    monthly_fee = fields.Monetary(string="Monthly Fee (excl. VAT)", required=True)
    residual_value = fields.Monetary(
        string="Purchase Option Price (excl. VAT)", required=True,
        help="Price paid by the company to keep the bicycle at the end.",
    )
    total_cost = fields.Monetary(
        string="Total Cost if Bought (excl. VAT)", compute="_compute_totals",
    )

    # ---------------------------------------------------------
    # 4. Statut et factures
    # ---------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("running", "Running"),
            ("bought", "Bought by Customer"),
            ("returned", "Bicycle Returned"),
            ("cancelled", "Cancelled"),
        ],
        default="draft", required=True, readonly=True, copy=False, tracking=True,
    )
    invoice_ids = fields.One2many("account.move", "leasing_contract_id", string="Invoices")
    invoiced_months = fields.Integer(compute="_compute_totals")
    invoice_count = fields.Integer(compute="_compute_totals")

    _sql_constraints = [
        ("duration_positive", "CHECK(duration_months > 0)", "The duration must be positive."),
        ("fee_positive", "CHECK(monthly_fee > 0)", "The monthly fee must be positive."),
        ("residual_not_negative", "CHECK(residual_value >= 0)", "The purchase option price cannot be negative."),
    ]

    @api.depends("partner_id", "partner_id.vat", "partner_id.country_id", "company_id")
    def _compute_fiscal_position_id(self):
        for contract in self:
            # Même règle que sur une facture : pays + n° de TVA => régime fiscal.
            positions = self.env["account.fiscal.position"].with_company(contract.company_id)
            contract.fiscal_position_id = (
                positions._get_fiscal_position(contract.partner_id)
                if contract.partner_id else positions
            )

    @api.depends("start_date", "duration_months")
    def _compute_end_date(self):
        for contract in self:
            contract.end_date = contract.start_date and (
                contract.start_date + relativedelta(months=contract.duration_months, days=-1)
            )

    @api.depends("monthly_fee", "duration_months", "residual_value", "invoice_ids.state")
    def _compute_totals(self):
        for contract in self:
            contract.total_cost = contract.monthly_fee * contract.duration_months + contract.residual_value
            valid = contract.invoice_ids.filtered(lambda m: m.state != "cancel")
            # Les factures de loyer sont celles qui ne portent pas le vélo lui-même.
            fees = valid.filtered(lambda m: contract.product_id not in m.invoice_line_ids.product_id)
            contract.invoiced_months = len(fees)
            contract.invoice_count = len(valid)

    @api.constrains("lot_id", "state")
    def _check_one_contract_per_bike(self):
        for contract in self.filtered(lambda c: c.state == "running"):
            if self.search_count([
                ("id", "!=", contract.id),
                ("lot_id", "=", contract.lot_id.id),
                ("state", "=", "running"),
            ]):
                raise ValidationError(_("This bicycle is already in a running leasing contract."))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("bike.leasing.contract") or "/"
        return super().create(vals_list)

    # ---------------------------------------------------------
    # 5. Actions des boutons
    # ---------------------------------------------------------
    def action_start(self):
        for contract in self:
            if contract.state != "draft":
                raise UserError(_("Only a draft contract can be started."))
            # Le leasing est une offre B2B : sans n° de TVA, pas de régime B2B possible.
            if not contract.partner_id.vat:
                raise UserError(_("Add the VAT number of %(company)s before starting a B2B leasing.",
                                  company=contract.partner_id.name))
            contract.state = "running"

    def _create_invoice(self, product, label, price):
        """Prépare une facture client en brouillon liée au contrat."""
        self.ensure_one()
        return self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": self.partner_id.id,
            "invoice_date": fields.Date.context_today(self),
            "leasing_contract_id": self.id,
            "fiscal_position_id": self.fiscal_position_id.id,
            "invoice_line_ids": [Command.create({
                "product_id": product.id,
                "name": label,
                "quantity": 1,
                "price_unit": price,
            })],
        })

    def action_invoice_next_month(self):
        self.ensure_one()
        if self.state != "running":
            raise UserError(_("Only a running contract can be invoiced."))
        if self.invoiced_months >= self.duration_months:
            raise UserError(_("All the months of this contract are already invoiced."))
        month = self.invoiced_months + 1
        period = self.start_date + relativedelta(months=month - 1)
        label = _("Leasing %(ref)s - bicycle %(serial)s - month %(month)s/%(total)s (%(period)s)",
                  ref=self.name, serial=self.lot_id.name, month=month,
                  total=self.duration_months, period=period.strftime("%m/%Y"))
        fee_product = self.env.ref("bike_retail_leasing.product_leasing_fee")
        invoice = self._create_invoice(fee_product, label, self.monthly_fee)
        return self._open_invoices(invoice)

    def action_exercise_option(self):
        self.ensure_one()
        if self.state != "running":
            raise UserError(_("The purchase option needs a running contract."))
        if self.invoiced_months < self.duration_months:
            raise UserError(_("Invoice every month before the purchase option (%(done)s/%(total)s).",
                              done=self.invoiced_months, total=self.duration_months))
        label = _("Purchase option %(ref)s - bicycle %(serial)s",
                  ref=self.name, serial=self.lot_id.name)
        invoice = self._create_invoice(self.product_id, label, self.residual_value)
        self.state = "bought"
        return self._open_invoices(invoice)

    def action_return_bike(self):
        for contract in self:
            if contract.state != "running":
                raise UserError(_("Only a running contract can end with a return."))
            contract.state = "returned"

    def action_cancel(self):
        for contract in self:
            if contract.invoice_ids.filtered(lambda m: m.state == "posted"):
                raise UserError(_("A contract with posted invoices cannot be cancelled."))
            contract.state = "cancelled"

    def _open_invoices(self, invoices=None):
        invoices = invoices or self.invoice_ids
        action = {
            "type": "ir.actions.act_window",
            "res_model": "account.move",
            "name": _("Leasing Invoices"),
        }
        if len(invoices) == 1:
            action.update({"view_mode": "form", "res_id": invoices.id})
        else:
            action.update({"view_mode": "list,form", "domain": [("id", "in", invoices.ids)]})
        return action

    def action_view_invoices(self):
        self.ensure_one()
        return self._open_invoices()

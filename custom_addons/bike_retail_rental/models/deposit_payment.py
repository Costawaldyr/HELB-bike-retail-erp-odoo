from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError
from odoo.tools import SQL


class RentalDepositPayment(models.Model):
    _name = "bike.rental.deposit.payment"
    _description = "Accounting payment linked to a rental deposit"
    _order = "id desc"
    _check_company_auto = True

    rental_id = fields.Many2one("bike.rental", required=True, ondelete="restrict", index=True, check_company=True)
    company_id = fields.Many2one("res.company", related="rental_id.company_id", store=True, readonly=True)
    currency_id = fields.Many2one("res.currency", related="rental_id.currency_id", readonly=True)
    payment_id = fields.Many2one("account.payment", required=True, ondelete="restrict", check_company=True)
    payment_date = fields.Date(related="payment_id.date", readonly=True)
    payment_type = fields.Selection(related="payment_id.payment_type", readonly=True)
    payment_amount = fields.Monetary(related="payment_id.amount", currency_field="currency_id", readonly=True)
    payment_state = fields.Selection(related="payment_id.state", readonly=True)

    _sql_constraints = [
        ("payment_unique", "unique(payment_id)", "A payment can be linked to only one rental deposit."),
    ]

    @api.model
    def _valid_payment(self, rental, payment):
        return bool(
            payment and payment.company_id == rental.company_id
            and payment.currency_id == rental.currency_id
            and payment.partner_type == "customer"
            and payment.partner_id.commercial_partner_id == rental.customer_id.commercial_partner_id
            and payment.payment_type in ("inbound", "outbound")
            and payment.amount > 0 and payment.state in ("in_process", "paid")
            and payment.move_id.state == "posted" and not payment.reconciled_invoice_ids
        )

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access("create")
        rentals = self.env["bike.rental"].browse([v.get("rental_id") for v in vals_list if v.get("rental_id")]).exists()
        rentals.check_access("read")
        if any(rental.company_id not in self.env.companies for rental in rentals):
            raise AccessError(_("A rental belongs to an unavailable company."))
        if rentals:
            self.env.cr.execute(SQL(
                "UPDATE bike_rental SET write_date = write_date WHERE id IN (SELECT id FROM bike_rental WHERE id = ANY(%s) ORDER BY id FOR NO KEY UPDATE)",
                rentals.ids,
            ))
        for vals in vals_list:
            rental = self.env["bike.rental"].browse(vals.get("rental_id")).exists()
            payment = self.env["account.payment"].browse(vals.get("payment_id")).exists()
            if not rental or not self._valid_payment(rental, payment):
                raise ValidationError(_("Select a posted customer payment not linked to an invoice, in this rental's company and currency."))
            if self.sudo().search_count([("payment_id", "=", payment.id)]):
                raise ValidationError(_("This payment is already linked to a rental deposit."))
        links = super().create(vals_list)
        for rental in rentals:
            all_links = self.sudo().search([("rental_id", "=", rental.id)])
            valid = all_links.filtered(lambda link: self._valid_payment(rental, link.payment_id))
            incoming = sum(valid.filtered(lambda link: link.payment_type == "inbound").mapped("payment_amount"))
            outgoing = sum(valid.filtered(lambda link: link.payment_type == "outbound").mapped("payment_amount"))
            if rental.currency_id.compare_amounts(outgoing, incoming) > 0:
                raise ValidationError(_("Linked refunds cannot exceed linked incoming payments."))
        return links

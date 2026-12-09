
# -*- coding: utf-8 -*-

from datetime import timedelta
from math import ceil

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools import SQL


SALESPERSON_GROUP = "bike_retail_base.group_bike_salesperson"
MECHANIC_GROUP = "bike_retail_base.group_bike_mechanic"

BOOKING_FIELDS = {
    "customer_id",
    "bike_lot_id",
    "pickup_warehouse_id",
    "start_date",
    "end_date",
    "deposit_expected",
}

TRANSITIONS = {
    "confirmed": (("draft",), SALESPERSON_GROUP),
    "in_progress": (("confirmed",), SALESPERSON_GROUP),
    "to_inspect": (("in_progress",), SALESPERSON_GROUP),
    "done": (("to_inspect",), MECHANIC_GROUP),
    "cancelled": (("draft", "confirmed"), SALESPERSON_GROUP),
}


class BikeRental(models.Model):
    _name = "bike.rental"
    _description = "Bike Rental Request"
    _rec_name = "reference"
    _order = "start_date desc, id desc"

    # ---------------------------------------------------------
    # 1. Identification
    # ---------------------------------------------------------

    reference = fields.Char(
        string="Reference",
        readonly=True,
        copy=False,
        default="New",
        index=True,
    )

    # ---------------------------------------------------------
    # 2. Customer and bicycle
    # ---------------------------------------------------------

    customer_id = fields.Many2one(
        "res.partner",
        string="Customer",
        required=True,
        ondelete="restrict",
    )

    bike_lot_id = fields.Many2one(
        "stock.lot",
        string="Bicycle Serial Number",
        required=True,
        ondelete="restrict",
        domain=[
            ("bike_usage", "=", "rental"),
            ("product_id.tracking", "=", "serial"),
        ],
    )

    pickup_warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Pickup Store",
        required=True,
        ondelete="restrict",
    )

    # ---------------------------------------------------------
    # 3. Rental period
    # ---------------------------------------------------------

    start_date = fields.Datetime(
        string="Start Date",
        required=True,
    )

    end_date = fields.Datetime(
        string="End Date",
        required=True,
    )

    duration = fields.Integer(
        string="Duration (Days)",
        compute="_compute_duration",
        store=True,
    )

    # ---------------------------------------------------------
    # 4. Pricing
    # ---------------------------------------------------------

    daily_price = fields.Float(string="Daily Rental Price", compute="_compute_prices", store=True)
    weekly_price = fields.Float(string="Weekly Rental Price", compute="_compute_prices", store=True)
    monthly_price = fields.Float(string="30-Day Rental Price", compute="_compute_prices", store=True)
    agreed_daily_price = fields.Float(readonly=True, copy=False)
    agreed_weekly_price = fields.Float(readonly=True, copy=False)
    agreed_monthly_price = fields.Float(readonly=True, copy=False)
    pricing_frozen = fields.Boolean(readonly=True, copy=False)

    total_price = fields.Float(
        string="Total Price",
        compute="_compute_total_price",
        store=True,
    )

    company_id = fields.Many2one(
        "res.company", related="pickup_warehouse_id.company_id", store=True, readonly=True,
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", readonly=True,
    )
    service_product_id = fields.Many2one(
        "product.product", string="Rental service for invoicing", ondelete="restrict",
        check_company=True,
        domain="[('type', '=', 'service'), ('sale_ok', '=', True), ('company_id', 'in', [False, company_id])]",
    )
    deposit_expected = fields.Monetary(
        string="Expected deposit (planning only)", currency_field="currency_id", default=0.0,
        help="Indicative amount only: this does not record a payment or accounting entry.",
    )
    invoice_ids = fields.One2many(
        "account.move", "bike_rental_id", string="Rental invoices", readonly=True,
        groups="account.group_account_invoice",
    )
    deposit_payment_link_ids = fields.One2many(
        "bike.rental.deposit.payment", "rental_id", string="Paiements liés à la caution",
        groups="account.group_account_invoice", copy=False,
    )
    deposit_linked_incoming = fields.Monetary(
        compute="_compute_deposit_links", currency_field="currency_id", groups="account.group_account_invoice",
        string="Paiements entrants liés",
    )
    deposit_linked_outgoing = fields.Monetary(
        compute="_compute_deposit_links", currency_field="currency_id", groups="account.group_account_invoice",
        string="Paiements sortants liés",
    )
    deposit_linked_balance = fields.Monetary(
        compute="_compute_deposit_links", currency_field="currency_id", groups="account.group_account_invoice",
        string="Différence des paiements liés",
    )
    deposit_links_need_review = fields.Boolean(
        compute="_compute_deposit_links", groups="account.group_account_invoice", string="Liens à vérifier",
    )

    # ---------------------------------------------------------
    # 5. Rental status
    # ---------------------------------------------------------

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("in_progress", "In Progress"),
            ("to_inspect", "Waiting for Inspection"),
            ("done", "Completed"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        readonly=True,
        copy=False,
    )

    # ---------------------------------------------------------
    # 6. Inspections
    # ---------------------------------------------------------

    inspection_ids = fields.One2many(
        "bike.rental.inspection",
        "rental_id",
        string="Inspections",
        copy=False,
    )

    # ---------------------------------------------------------
    # 7. SQL constraints
    # ---------------------------------------------------------

    _sql_constraints = [
        (
            "rental_dates_check",
            "CHECK(end_date > start_date)",
            "The end date must be after the start date.",
        ),
    ]

    # ---------------------------------------------------------
    # 8. Computed fields
    # ---------------------------------------------------------

    @api.depends("start_date", "end_date")
    def _compute_duration(self):

        seconds_per_day = timedelta(days=1).total_seconds()

        for rental in self:
            if rental.start_date and rental.end_date:
                difference = rental.end_date - rental.start_date

                rental.duration = ceil(
                    difference.total_seconds() / seconds_per_day
                )
            else:
                rental.duration = 0

    @api.depends(
        "bike_lot_id.daily_rental_price", "bike_lot_id.weekly_rental_price",
        "bike_lot_id.monthly_rental_price", "pricing_frozen", "agreed_daily_price",
        "agreed_weekly_price", "agreed_monthly_price",
    )
    def _compute_prices(self):
        for rental in self:
            if rental.pricing_frozen:
                rental.daily_price = rental.agreed_daily_price
                rental.weekly_price = rental.agreed_weekly_price
                rental.monthly_price = rental.agreed_monthly_price
            else:
                rental.daily_price = rental.bike_lot_id.daily_rental_price
                rental.weekly_price = rental.bike_lot_id.weekly_rental_price
                rental.monthly_price = rental.bike_lot_id.monthly_rental_price

    @api.depends("duration", "daily_price", "weekly_price", "monthly_price")
    def _compute_total_price(self):
        for rental in self:
            # Least expensive combination covering the requested whole days.
            # A zero weekly/monthly rate disables that package.
            costs = [0.0]
            for days in range(1, max(rental.duration, 0) + 1):
                choices = [costs[days - 1] + rental.daily_price]
                if rental.weekly_price:
                    choices.append(costs[max(0, days - 7)] + rental.weekly_price)
                if rental.monthly_price:
                    choices.append(costs[max(0, days - 30)] + rental.monthly_price)
                costs.append(min(choices))
            rental.total_price = costs[-1]

    @api.depends(
        "deposit_payment_link_ids", "deposit_payment_link_ids.payment_id.state",
        "deposit_payment_link_ids.payment_id.move_id.state", "deposit_payment_link_ids.payment_id.amount",
        "deposit_payment_link_ids.payment_id.payment_type", "deposit_payment_link_ids.payment_id.reconciled_invoice_ids",
    )
    def _compute_deposit_links(self):
        link_model = self.env["bike.rental.deposit.payment"]
        for rental in self:
            links = rental.deposit_payment_link_ids
            valid = links.filtered(lambda link: link_model._valid_payment(rental, link.payment_id))
            incoming = sum(valid.filtered(lambda link: link.payment_type == "inbound").mapped("payment_amount"))
            outgoing = sum(valid.filtered(lambda link: link.payment_type == "outbound").mapped("payment_amount"))
            rental.deposit_linked_incoming = incoming
            rental.deposit_linked_outgoing = outgoing
            rental.deposit_linked_balance = incoming - outgoing
            rental.deposit_links_need_review = (len(valid) != len(links) or
                rental.currency_id.compare_amounts(outgoing, incoming) > 0)

    # ---------------------------------------------------------
    # 9. Create
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):

        for vals in vals_list:

            if {"pricing_frozen", "agreed_daily_price", "agreed_weekly_price", "agreed_monthly_price"}.intersection(vals):
                raise AccessError(_("Agreed prices are set when a rental is confirmed."))

            start = fields.Datetime.to_datetime(vals.get("start_date"))
            end = fields.Datetime.to_datetime(vals.get("end_date"))
            if start and end and start >= end:
                raise ValidationError(_("The end date must be after the start date."))

            # Every new rental must start in draft.
            if vals.get("state", "draft") != "draft":
                raise ValidationError(
                    _("A new rental must start in draft.")
                )

            vals["state"] = "draft"
            self._validate_dates(vals.get("start_date"), vals.get("end_date"))

            # Generate a unique reference using the rental sequence.
            if vals.get("reference", "New") == "New":
                vals["reference"] = (
                    self.env["ir.sequence"].next_by_code("bike.rental")
                    or "New"
                )

        return super().create(vals_list)

    # ---------------------------------------------------------
    # 10. Write and status transitions
    # ---------------------------------------------------------

    def write(self, vals):

        if {"pricing_frozen", "agreed_daily_price", "agreed_weekly_price", "agreed_monthly_price"}.intersection(vals):
            raise AccessError(_("Agreed prices cannot be changed manually."))

        if vals.get("state") == "confirmed" and BOOKING_FIELDS.intersection(vals):
            raise UserError(_("Save booking details before confirming the rental."))

        if "service_product_id" in vals:
            if not self.env.user.has_group(SALESPERSON_GROUP):
                raise AccessError(_("Only a salesperson can select the rental service."))
            if any(rental.state == "cancelled" for rental in self):
                raise UserError(_("A cancelled rental cannot be invoiced."))
            if self.env["account.move"].sudo().search_count([
                ("bike_rental_id", "in", self.ids),
                ("move_type", "=", "out_invoice"), ("state", "!=", "cancel"),
                ("bike_rental_damage_inspection_id", "=", False),
            ]):
                raise UserError(_("Cancel the existing invoice before changing the rental service."))

        # Booking information can only be modified by a salesperson
        # while the rental is still in draft.
        if BOOKING_FIELDS.intersection(vals):

            if not self.env.user.has_group(SALESPERSON_GROUP):
                raise AccessError(
                    _("Only a salesperson can modify rental details.")
                )

            if any(rental.state != "draft" for rental in self):
                raise UserError(
                    _("Rental details can only be modified in draft.")
                )

            if "start_date" in vals or "end_date" in vals:
                for rental in self:
                    start = fields.Datetime.to_datetime(vals.get("start_date", rental.start_date))
                    end = fields.Datetime.to_datetime(vals.get("end_date", rental.end_date))
                    if start and end and start >= end:
                        raise ValidationError(_("The end date must be after the start date."))

        # Validate every requested status transition.
        if "state" in vals:

            target_state = vals["state"]
            transition = TRANSITIONS.get(target_state)

            if not transition:
                raise UserError(
                    _("This status transition is not allowed.")
                )

            allowed_states, required_group = transition

            if not self.env.user.has_group(required_group):
                raise AccessError(
                    _("Your role does not allow this action.")
                )

            for rental in self:

                if rental.state not in allowed_states:
                    raise UserError(
                        _("This action is not allowed in the current status.")
                    )

                # A passed departure inspection is mandatory
                # before the bicycle can be handed over.
                if target_state == "in_progress":
                    if not rental._latest_inspection_passed("departure"):
                        raise ValidationError(
                            _("A successful departure inspection is required "
                              "before starting the rental.")
                        )

                # A passed return inspection and completed maintenance
                # are required before closing the rental.
                if target_state == "done":

                    if not rental._latest_inspection_passed("return"):
                        raise ValidationError(
                            _("A successful return inspection is required.")
                        )

                    rental._check_return_maintenance()

            self.check_access("write")
            bikes = self.bike_lot_id
            if "bike_lot_id" in vals:
                bikes = self.env["stock.lot"].browse(vals["bike_lot_id"])
            if bikes:
                # Write a row version so a concurrent transaction with a stale
                # snapshot is retried before it can check bicycle availability.
                # Lock multiple bicycles in ID order to avoid lock inversion.
                self.env.cr.execute(SQL("""
                    UPDATE stock_lot SET write_date = write_date
                    WHERE id IN (
                        SELECT id FROM stock_lot
                        WHERE id = ANY(%s) ORDER BY id FOR NO KEY UPDATE
                    )
                """, bikes.ids))

        if vals.get("state") == "confirmed":
            for rental in self:
                super(BikeRental, rental).write({
                    "agreed_daily_price": rental.daily_price,
                    "agreed_weekly_price": rental.weekly_price,
                    "agreed_monthly_price": rental.monthly_price,
                    "pricing_frozen": True,
                })

        return super().write(vals)

    # ---------------------------------------------------------
    # 11. Inspection validation
    # ---------------------------------------------------------

    def _latest_inspection_passed(self, inspection_type):

        self.ensure_one()

        latest_inspection = self.env[
            "bike.rental.inspection"
        ].sudo().search(
            [
                ("rental_id", "=", self.id),
                ("inspection_type", "=", inspection_type),
            ],
            order="inspection_date desc, id desc",
            limit=1,
        )

        return bool(
            latest_inspection
            and latest_inspection.result == "passed"
        )

    def _check_return_maintenance(self):

        self.ensure_one()

        scrap_stage = self.env.ref("maintenance.stage_4", raise_if_not_found=False)

        failed_returns = self.inspection_ids.filtered(
            lambda inspection:
                inspection.inspection_type == "return"
                and inspection.result == "failed"
        )
        scrapped_stage = self.env.ref("maintenance.stage_4", raise_if_not_found=False)

        for inspection in failed_returns:

            request = inspection.maintenance_request_id

            if not request:
                raise ValidationError(
                    _("A maintenance request is required for every "
                      "failed return inspection.")
                )

            if not request.stage_id.done or request.archive or request.stage_id == scrap_stage:
                raise ValidationError(
                    _("Complete the maintenance request for every "
                      "failed return inspection before closing the rental.")
                )

    # ---------------------------------------------------------
    # 12. Rental actions
    # ---------------------------------------------------------

    def action_confirm(self):

        self.write({"state": "confirmed"})

    def action_start_rental(self):

        self.write({"state": "in_progress"})

    def action_register_return(self):

        self.write({"state": "to_inspect"})

        for rental in self:
            # The role check occurs in write(); this updates only the linked lot.
            rental.bike_lot_id.sudo().write({"bike_state": "maintenance"})

    def action_validate_inspection(self):

        self.write({"state": "done"})

        for rental in self:
            rental.bike_lot_id.sudo().write({"bike_state": "available"})

    def action_cancel(self):

        self.write({"state": "cancelled"})

    def action_create_draft_invoice(self):
        """Prepare one draft invoice; accounting users decide whether to post it."""
        self.ensure_one()
        self.check_access("read")
        self.env["account.move"].check_access("create")
        if self.company_id not in self.env.companies:
            raise AccessError(_("The rental belongs to an unavailable company."))
        if self.state not in ("confirmed", "in_progress", "to_inspect", "done"):
            raise UserError(_("Confirm the rental before preparing an invoice."))
        if not self.service_product_id:
            raise UserError(_("Select a rental service product before preparing an invoice."))
        # Serialize requests for the same rental, including stale transactions.
        self.env.cr.execute(SQL(
            "UPDATE bike_rental SET write_date = write_date WHERE id = %s", self.id,
        ))
        existing = self.env["account.move"].sudo().search_count([
            ("bike_rental_id", "=", self.id),
            ("move_type", "=", "out_invoice"),
            ("state", "!=", "cancel"),
            ("bike_rental_damage_inspection_id", "=", False),
        ])
        if existing:
            raise UserError(_("An uncancelled invoice already exists for this rental."))
        invoice = self.env["account.move"].with_company(self.company_id).create({
            "move_type": "out_invoice",
            "company_id": self.company_id.id,
            "partner_id": self.customer_id.id,
            "bike_rental_id": self.id,
            "invoice_origin": self.reference,
            "invoice_line_ids": [(0, 0, {
                "product_id": self.service_product_id.id,
                "name": _("Bicycle rental %(reference)s", reference=self.reference),
                "quantity": 1,
                "price_unit": self.total_price,
            })],
        })
        return {
            "type": "ir.actions.act_window", "res_model": "account.move",
            "res_id": invoice.id, "view_mode": "form", "target": "current",
        }

    def action_open_damage_invoice_wizard(self):
        self.ensure_one()
        self.check_access("read")
        self.env["account.move"].check_access("create")
        if self.state not in ("to_inspect", "done"):
            raise UserError(_("Damage can only be invoiced after the bicycle is returned."))
        return {
            "type": "ir.actions.act_window", "res_model": "bike.rental.damage.invoice.wizard",
            "view_mode": "form", "target": "new", "context": {"default_rental_id": self.id},
        }

    # ---------------------------------------------------------
    # 13. Date validation
    # ---------------------------------------------------------

    @api.constrains("start_date", "end_date")
    def _check_dates(self):

        for rental in self:
            rental._validate_dates(rental.start_date, rental.end_date)

    @api.constrains("deposit_expected", "service_product_id")
    def _check_financial_inputs(self):
        for rental in self:
            if rental.deposit_expected < 0:
                raise ValidationError(_("The expected deposit cannot be negative."))
            if rental.service_product_id and (
                rental.service_product_id.type != "service" or not rental.service_product_id.sale_ok
                or (rental.service_product_id.company_id
                    and rental.service_product_id.company_id != rental.company_id)
            ):
                raise ValidationError(_("Select a saleable service product for rental invoicing."))

    def _validate_dates(self, start_date, end_date):
        start = fields.Datetime.to_datetime(start_date)
        end = fields.Datetime.to_datetime(end_date)
        if start and end and start >= end:
            raise ValidationError(_("The end date must be after the start date."))

    # ---------------------------------------------------------
    # 14. Bicycle validation
    # ---------------------------------------------------------

    @api.constrains("bike_lot_id", "state")
    def _check_bicycle_for_rental(self):

        for rental in self:

            if rental.state not in (
                "draft",
                "confirmed",
                "in_progress",
            ):
                continue

            bicycle = rental.bike_lot_id

            if (
                bicycle.bike_usage != "rental"
                or bicycle.product_id.tracking != "serial"
            ):
                raise ValidationError(
                    _("Select a serial-tracked bicycle configured for rental.")
                )

    # ---------------------------------------------------------
    # 15. Pickup stock validation
    # ---------------------------------------------------------

    @api.constrains(
        "state",
        "bike_lot_id",
        "pickup_warehouse_id",
    )
    def _check_pickup_stock(self):

        for rental in self:

            if rental.state not in ("confirmed", "in_progress"):
                continue

            warehouse = rental.pickup_warehouse_id

            if not warehouse:
                raise ValidationError(
                    _("A pickup store is required.")
                )

            quants = self.env["stock.quant"].search([
                ("lot_id", "=", rental.bike_lot_id.id),
                ("company_id", "=", warehouse.company_id.id),
                ("location_id", "child_of", warehouse.lot_stock_id.id),
                ("location_id.usage", "=", "internal"),
            ])

            available_quantity = sum(
                quants.mapped("available_quantity")
            )

            if available_quantity <= 0:
                raise ValidationError(
                    _("This bicycle is not available in the pickup store.")
                )

    # ---------------------------------------------------------
    # 16. Bicycle availability and overlapping reservations
    # ---------------------------------------------------------

    @api.constrains(
        "state",
        "bike_lot_id",
        "start_date",
        "end_date",
    )
    def _check_bicycle_availability(self):

        for rental in self:

            if rental.state not in ("confirmed", "in_progress"):
                continue

            other_rentals = [
                # New records are also used for a read-only availability preview.
                ("id", "!=", rental.id or 0),
                ("bike_lot_id", "=", rental.bike_lot_id.id),
            ]

            # A bicycle waiting for its return inspection
            # cannot be reserved again.
            inspection_pending = self.search(
                other_rentals + [
                    ("state", "=", "to_inspect"),
                ],
                limit=1,
            )

            if inspection_pending:
                raise ValidationError(
                    _("This bicycle is waiting for a return inspection.")
                )

            # A bicycle cannot be rented to two customers at once.
            if rental.state == "in_progress":

                current_rental = self.search(
                    other_rentals + [
                        ("state", "=", "in_progress"),
                    ],
                    limit=1,
                )

                if current_rental:
                    raise ValidationError(
                        _("This bicycle is already rented to another customer.")
                    )

            # Check whether another confirmed or active rental
            # overlaps with the requested rental period.
            overlapping_rentals = self.search(
                other_rentals + [
                    ("state", "in", ["confirmed", "in_progress"]),
                    ("start_date", "<", rental.end_date),
                    ("end_date", ">", rental.start_date),
                ],
                limit=1,
            )

            if overlapping_rentals:
                raise ValidationError(
                    _("This bicycle is already reserved during this period.")
                )

    # ---------------------------------------------------------
    # 17. Delete
    # ---------------------------------------------------------

    def unlink(self):

        for rental in self:

            if rental.state != "draft":
                raise UserError(
                    _("Only draft rentals can be deleted.")
                )

        return super().unlink()

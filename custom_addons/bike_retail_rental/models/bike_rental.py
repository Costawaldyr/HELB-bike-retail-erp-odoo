# -*- coding: utf-8 -*-
from datetime import timedelta
from math import ceil
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class BikeRental(models.Model):
    _name = "bike.rental"
    _description = "Bike Rental Request"
    _rec_name = "reference"
    _order = "start_date desc, id desc"

    # ---------------------------------------------------------
    # Identification
    # ---------------------------------------------------------

    reference = fields.Char(
        string="Reference",
        readonly=True,
        copy=False,
        default="New",
        index=True,
    )

    # ---------------------------------------------------------
    # Customer and bicycle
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
    # Rental period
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
    # Pricing
    # ---------------------------------------------------------

    daily_price = fields.Float(
        string="Daily Rental Price",
        related="bike_lot_id.daily_rental_price",
        store=True,
        readonly=True,
    )

    total_price = fields.Float(
        string="Total Price",
        compute="_compute_total_price",
        store=True,
    )

    # ---------------------------------------------------------
    # Status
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
    # Inspections
    # ---------------------------------------------------------

    inspection_ids = fields.One2many(
        "bike.rental.inspection",
        "rental_id",
        string="Return Inspections",
        copy=False,
    )

    # ---------------------------------------------------------
    # SQL constraints
    # ---------------------------------------------------------

    _sql_constraints = [
        (
            "rental_dates_check",
            "CHECK(end_date > start_date)",
            "The end date must be after the start date.",
        ),
    ]

    # ---------------------------------------------------------
    # Computed fields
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

    @api.depends("duration", "daily_price")
    def _compute_total_price(self):
        for rental in self:
            rental.total_price = (
                rental.duration * rental.daily_price
            )

    # ---------------------------------------------------------
    # Create
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:

            # A new rental must always start in draft.
            if vals.get("state", "draft") != "draft":
                raise ValidationError(
                    _("A new rental must start in draft.")
                )

            vals["state"] = "draft"

            # Generate the rental reference automatically.
            if vals.get("reference", "New") == "New":
                vals["reference"] = (
                    self.env["ir.sequence"].next_by_code("bike.rental")
                    or "New"
                )

        return super().create(vals_list)

    # ---------------------------------------------------------
    # Write
    # ---------------------------------------------------------

    def write(self, vals):
        booking_fields = {
            "customer_id",
            "bike_lot_id",
            "pickup_warehouse_id",
            "start_date",
            "end_date",
        }

        if booking_fields.intersection(vals):
            if not self.env.user.has_group(
                "bike_retail_base.group_bike_salesperson"
            ):
                raise AccessError(
                    _("Only a salesperson can modify rental details.")
                )

            if any(rental.state != "draft" for rental in self):
                raise UserError(
                    _("Rental details can only be modified in draft.")
                )

        if "state" in vals:
            transitions = {
                "confirmed": (
                    ("draft",),
                    "bike_retail_base.group_bike_salesperson",
                ),
                "in_progress": (
                    ("confirmed",),
                    "bike_retail_base.group_bike_salesperson",
                ),
                "to_inspect": (
                    ("in_progress",),
                    "bike_retail_base.group_bike_salesperson",
                ),
                "done": (
                    ("to_inspect",),
                    "bike_retail_base.group_bike_mechanic",
                ),
                "cancelled": (
                    ("draft", "confirmed"),
                    "bike_retail_base.group_bike_salesperson",
                ),
            }

            transition = transitions.get(vals["state"])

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

                if vals["state"] == "done":
                    latest_inspection = self.env[
                        "bike.rental.inspection"
                    ].search(
                        [("rental_id", "=", rental.id)],
                        order="inspection_date desc, id desc",
                        limit=1,
                    )

                    if (
                        not latest_inspection
                        or latest_inspection.result != "passed"
                    ):
                        raise ValidationError(
                            _("A successful return inspection is required.")
                        )

        return super().write(vals)

    # ---------------------------------------------------------
    # Actions
    # ---------------------------------------------------------

    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_start_rental(self):
        self.write({"state": "in_progress"})

    def action_register_return(self):
        self.write({"state": "to_inspect"})

        for rental in self:
            rental.bike_lot_id.bike_state = "maintenance"

    def action_validate_inspection(self):
        self.write({"state": "done"})

        for rental in self:
            rental.bike_lot_id.bike_state = "available"

    def action_cancel(self):
        self.write({"state": "cancelled"})

    # ---------------------------------------------------------
    # Date validation
    # ---------------------------------------------------------

    @api.constrains("start_date", "end_date")
    def _check_dates(self):
        for rental in self:
            if (
                rental.start_date
                and rental.end_date
                and rental.start_date >= rental.end_date
            ):
                raise ValidationError(
                    _("The end date must be after the start date.")
                )

    # ---------------------------------------------------------
    # Bicycle validation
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
    # Stock validation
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
    # Availability validation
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
                ("id", "!=", rental.id),
                ("bike_lot_id", "=", rental.bike_lot_id.id),
            ]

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


    def unlink(self):
        for rental in self:
            if rental.state != "draft":
                raise UserError(
                    _("Only draft rentals can be deleted.")
                )

        return super().unlink()
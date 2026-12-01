# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class BikeRentalInspection(models.Model):
    _name = "bike.rental.inspection"
    _description = "Bicycle Rental Return Inspection"
    _order = "inspection_date desc, id desc"

    rental_id = fields.Many2one(
        "bike.rental",
        string="Rental",
        required=True,
        ondelete="restrict",
    )

    bicycle_id = fields.Many2one(
        related="rental_id.bike_lot_id",
        string="Bicycle",
        store=True,
        readonly=True,
    )

    inspection_date = fields.Datetime(
        string="Inspection Date",
        default=fields.Datetime.now,
        required=True,
    )

    inspected_by = fields.Many2one(
        "res.users",
        string="Inspected By",
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )

    result = fields.Selection(
        [
            ("passed", "Passed"),
            ("failed", "Failed"),
        ],
        string="Inspection Result",
        required=True,
    )

    damage_reported = fields.Boolean(
        string="Damage Reported",
        default=False,
    )

    notes = fields.Text(
        string="Inspection Notes",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group(
            "bike_retail_base.group_bike_mechanic"
        ):
            raise AccessError(
                _("Only a mechanic can register a return inspection.")
            )

        for vals in vals_list:
            rental = self.env["bike.rental"].browse(
                vals.get("rental_id")
            )

            vals["inspected_by"] = self.env.uid

            if not rental.exists():
                raise ValidationError(
                    _("The selected rental does not exist.")
                )

            if rental.state != "to_inspect":
                raise UserError(
                    _("The rental must be waiting for inspection.")
                )

            if vals.get("result") == "failed":
                vals["damage_reported"] = True

        inspections = super().create(vals_list)

        for inspection in inspections:
            if inspection.result == "failed":
                inspection.bicycle_id.bike_state = "maintenance"

        return inspections

    def write(self, vals):
        if not self.env.user.has_group(
            "bike_retail_base.group_bike_mechanic"
        ):
            raise AccessError(
                _("Only a mechanic can modify an inspection.")
            )

        if "rental_id" in vals:
            raise UserError(
                _("An inspection cannot be moved to another rental.")
            )

        for inspection in self:
            if inspection.rental_id.state != "to_inspect":
                raise UserError(
                    _("Only inspections of rentals waiting for inspection can be modified.")
                )

        if vals.get("result") == "failed":
            vals["damage_reported"] = True

        result = super().write(vals)

        for inspection in self:
            if inspection.result == "failed":
                inspection.bicycle_id.bike_state = "maintenance"

        return result

    def unlink(self):
        if not self.env.user.has_group(
            "bike_retail_base.group_bike_mechanic"
        ):
            raise AccessError(
                _("Only a mechanic can delete an inspection.")
            )

        for inspection in self:
            if inspection.rental_id.state != "to_inspect":
                raise UserError(
                    _("An inspection can only be deleted while the rental is waiting for inspection.")
                )

        return super().unlink()

    @api.constrains("result", "damage_reported")
    def _check_inspection_result(self):
        for inspection in self:
            if inspection.result == "failed" and not inspection.damage_reported:
                raise ValidationError(
                    _("A failed inspection must report damage.")
                )

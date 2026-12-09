
# -*- coding: utf-8 -*-

from markupsafe import escape

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

from .bike_rental import MECHANIC_GROUP


class BikeRentalInspection(models.Model):
    _name = "bike.rental.inspection"
    _description = "Bike Rental Inspection"
    _order = "inspection_date desc, id desc"

    # ---------------------------------------------------------
    # 1. Inspection information
    # ---------------------------------------------------------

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

    inspection_type = fields.Selection(
        [
            ("departure", "Departure"),
            ("return", "Return"),
        ],
        string="Inspection Type",
        default="return",
        required=True,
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

    # ---------------------------------------------------------
    # 2. Link with the maintenance module
    # ---------------------------------------------------------

    maintenance_request_id = fields.Many2one(
        "maintenance.request",
        string="Maintenance Request",
        ondelete="restrict",
        readonly=True,
        copy=False,
        index=True,
    )

    # ---------------------------------------------------------
    # 3. Create inspection
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):

        # Only mechanics can register inspections.
        if not self.env.user.has_group(MECHANIC_GROUP):
            raise AccessError(
                _("Only a mechanic can register an inspection.")
            )

        for vals in vals_list:

            # Maintenance requests must be created from a failed
            # return inspection, using action_open_maintenance().
            if vals.get("maintenance_request_id"):
                raise ValidationError(
                    _("Open the maintenance request from the failed inspection.")
                )

            vals["inspected_by"] = self.env.uid

            # A failed inspection automatically reports damage.
            if vals.get("result") == "failed":
                vals["damage_reported"] = True

        inspections = super().create(vals_list)

        # The validated inspection owns this inventory status update.
        for inspection in inspections:
            if inspection.result == "failed":
                # The mechanic role was checked above; do not grant full stock rights.
                inspection.bicycle_id.sudo().write({"bike_state": "maintenance"})

        return inspections

    # ---------------------------------------------------------
    # 4. Modify inspection
    # ---------------------------------------------------------

    def write(self, vals):

        if not self.env.user.has_group(MECHANIC_GROUP):
            raise AccessError(
                _("Only a mechanic can modify an inspection.")
            )

        # An inspection cannot be transferred to another rental
        # or changed from departure to return after creation.
        if "rental_id" in vals or "inspection_type" in vals:
            raise UserError(
                _("The rental and inspection type cannot be changed.")
            )

        # The maintenance link is managed by the maintenance action.
        # Only its internal sudo operation can update this field.
        if "maintenance_request_id" in vals and not self.env.su:
            raise AccessError(
                _("The maintenance request link cannot be modified manually.")
            )

        for inspection in self:

            if inspection.inspection_type == "departure":
                if inspection.rental_id.state != "confirmed":
                    raise UserError(
                        _("A departure inspection can only be modified "
                          "while the rental is confirmed.")
                    )

            elif inspection.rental_id.state != "to_inspect":
                raise UserError(
                    _("A return inspection can only be modified "
                      "while the rental is waiting for inspection.")
                )

        if vals.get("result") == "failed":
            vals["damage_reported"] = True

        result = super().write(vals)

        for inspection in self:
            if inspection.result == "failed":
                inspection.bicycle_id.sudo().write({"bike_state": "maintenance"})

        return result

    # ---------------------------------------------------------
    # 5. Delete inspection
    # ---------------------------------------------------------

    def unlink(self):

        if not self.env.user.has_group(MECHANIC_GROUP):
            raise AccessError(
                _("Only a mechanic can delete an inspection.")
            )

        for inspection in self:

            if inspection.inspection_type == "departure":
                if inspection.rental_id.state != "confirmed":
                    raise UserError(
                        _("A departure inspection can only be deleted "
                          "while the rental is confirmed.")
                    )

            elif inspection.rental_id.state != "to_inspect":
                raise UserError(
                    _("A return inspection can only be deleted "
                      "while the rental is waiting for inspection.")
                )

        return super().unlink()

    # ---------------------------------------------------------
    # 6. Business rules
    # ---------------------------------------------------------

    @api.constrains("rental_id", "inspection_type")
    def _check_rental_state(self):

        for inspection in self:

            if inspection.inspection_type == "departure":
                if inspection.rental_id.state != "confirmed":
                    raise ValidationError(
                        _("The rental must be confirmed to register "
                          "a departure inspection.")
                    )

            elif inspection.rental_id.state != "to_inspect":
                raise ValidationError(
                    _("The rental must be waiting for inspection "
                      "to register a return inspection.")
                )

    @api.constrains("result", "damage_reported", "inspection_type")
    def _check_inspection_result(self):

        for inspection in self:

            if (
                inspection.result == "failed"
                and not inspection.damage_reported
            ):
                raise ValidationError(
                    _("A failed inspection must report damage.")
                )

            # A passed return inspection must also satisfy
            # the rental maintenance validation rules.
            if (
                inspection.inspection_type == "return"
                and inspection.result == "passed"
            ):
                inspection.rental_id._check_return_maintenance()

    # ---------------------------------------------------------
    # 7. Open a maintenance request
    # ---------------------------------------------------------

    def action_open_maintenance(self):

        self.ensure_one()
        self.check_access("read")

        if not self.env.user.has_group(MECHANIC_GROUP):
            raise AccessError(
                _("Only a mechanic can open a maintenance request.")
            )

        if (
            self.inspection_type != "return"
            or self.result != "failed"
        ):
            raise UserError(
                _("Maintenance is only available for a failed return inspection.")
            )

        request = self.maintenance_request_id

        # Create the maintenance request only once.
        if not request:

            rental = self.rental_id

            if rental.state != "to_inspect":
                raise UserError(
                    _("The rental must be waiting for inspection "
                      "to open a maintenance request.")
                )

            company = rental.pickup_warehouse_id.company_id

            request = self.env["maintenance.request"].with_company(company).create({
                "name": _("Return inspection failed - Bicycle %s",
                          rental.bike_lot_id.name),
                "company_id": company.id,
                "maintenance_type": "corrective",
                "user_id": self.env.uid,
                "description": str(escape(self.notes or "")),
            })

            # Link the maintenance request to this inspection.
            self.sudo().write({
                "maintenance_request_id": request.id,
            })

        return {
            "type": "ir.actions.act_window",
            "name": _("Maintenance Request"),
            "res_model": "maintenance.request",
            "res_id": request.id,
            "views": [(False, "form")],
            "target": "current",
        }

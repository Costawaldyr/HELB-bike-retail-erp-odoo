from markupsafe import escape

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

from .bike_rental import MECHANIC_GROUP


class BikeRentalInspection(models.Model):
    _name = "bike.rental.inspection"
    _description = "Bike Rental Inspection"
    _order = "id desc"

    rental_id = fields.Many2one(
        "bike.rental",
        string="Location",
        required=True,
        ondelete="restrict",
    )
    inspection_type = fields.Selection(
        [("departure", "Départ"), ("return", "Retour")],
        string="Type de contrôle",
        default="return",
        required=True,
    )

    result = fields.Selection(
        [
            ("passed", "Conforme"),
            ("failed", "Non conforme"),
        ],
        string="Résultat",
        required=True,
    )
    notes = fields.Text(string="Observations")
    maintenance_request_id = fields.Many2one(
        "maintenance.request",
        string="Intervention",
        ondelete="restrict",
        readonly=True,
        copy=False,
        index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("default_maintenance_request_id") or any(
            vals.get("maintenance_request_id") for vals in vals_list
        ):
            raise ValidationError(_("Ouvre l'intervention depuis le contrôle non conforme."))
        return super().create(vals_list)

    @api.constrains("rental_id", "inspection_type", "result")
    def _check_rental_state(self):
        for inspection in self:
            if inspection.inspection_type == "departure":
                if inspection.rental_id.state != "confirmed":
                    raise ValidationError(
                        _("La location doit être confirmée pour enregistrer le contrôle de départ.")
                    )
            elif inspection.rental_id.state != "to_inspect":
                raise ValidationError(
                    _("La location doit être à contrôler pour enregistrer le contrôle de retour.")
                )
            elif inspection.result == "passed":
                inspection.rental_id._check_return_maintenance()

    def action_open_maintenance(self):
        self.ensure_one()
        self.check_access("read")
        if not self.env.user.has_group(MECHANIC_GROUP):
            raise AccessError(_("Seul un mécanicien peut ouvrir l'intervention."))
        if self.inspection_type != "return" or self.result != "failed":
            raise UserError(_("L'intervention concerne un contrôle de retour non conforme."))

        request = self.maintenance_request_id
        if not request:
            rental = self.rental_id
            if rental.state != "to_inspect":
                raise UserError(_("La location doit être à contrôler pour ouvrir une intervention."))
            company = rental.pickup_warehouse_id.company_id
            request = self.env["maintenance.request"].with_company(company).create({
                "name": _("Retour non conforme - vélo %s", rental.bike_lot_id.name),
                "company_id": company.id,
                "maintenance_type": "corrective",
                "user_id": self.env.uid,
                "description": escape(self.notes or ""),
            })
            # Inspection details are immutable for mechanics. Only this link is written here.
            self.sudo().maintenance_request_id = request

        return {
            "type": "ir.actions.act_window",
            "name": _("Intervention"),
            "res_model": "maintenance.request",
            "res_id": request.id,
            "views": [(False, "form")],
            "target": "current",
        }

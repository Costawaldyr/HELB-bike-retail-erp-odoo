from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class BikeRentalInspection(models.Model):
    _name = "bike.rental.inspection"
    _description = "Bike Rental Return Inspection"
    _order = "id desc"

    rental_id = fields.Many2one(
        "bike.rental",
        string="Location",
        required=True,
        ondelete="restrict",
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

    @api.constrains("rental_id")
    def _check_rental_state(self):
        for inspection in self:
            if inspection.rental_id.state != "to_inspect":
                raise ValidationError(
                    _("La location doit être à contrôler pour enregistrer un contrôle.")
                )
from odoo import fields, models


class MaintenanceRequest(models.Model):
    _inherit = "maintenance.request"

    bike_rental_inspection_ids = fields.One2many(
        "bike.rental.inspection",
        "maintenance_request_id",
        string="Contrôles de location",
        readonly=True,
    )

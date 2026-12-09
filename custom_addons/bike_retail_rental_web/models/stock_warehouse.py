from odoo import fields, models


class StockWarehouse(models.Model):
    _inherit = "stock.warehouse"

    bike_rental_online = fields.Boolean(
        string="Allow online bicycle rental pickup",
        help="Only explicitly enabled stores are offered for online rentals.",
        default=False,
    )

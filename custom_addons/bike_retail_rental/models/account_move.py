from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    bike_rental_id = fields.Many2one(
        "bike.rental", string="Bicycle rental", readonly=True,
        ondelete="restrict", copy=False, index=True, check_company=True,
    )

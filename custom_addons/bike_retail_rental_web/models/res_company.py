from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    bike_rental_web_service_user_id = fields.Many2one(
        "res.users", string="Online rental service user", groups="base.group_system",
        help="Dedicated internal user with the Bike Retail salesperson role and access to this company.",
        ondelete="restrict",
    )

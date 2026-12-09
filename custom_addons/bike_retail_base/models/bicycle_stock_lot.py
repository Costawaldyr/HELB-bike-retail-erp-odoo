# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class StockLot(models.Model):
    _inherit = 'stock.lot'

    bike_usage = fields.Selection(
        selection=[
            ('sale', 'For Sale'),
            ('rental', 'For Rental'),
        ],
        string='Bicycle Usage',
    )

    bike_state = fields.Selection(
        selection=[
            ('available', 'Available'),
            ('reserved', 'Reserved'),
            ('rented', 'Rented'),
            ('maintenance', 'Under Maintenance'),
        ],
        string='Bicycle Status',
        default='available',
    )

    daily_rental_price = fields.Float(
        string='Daily Rental Price',
        default=0.0,
    )

    weekly_rental_price = fields.Float(string='Weekly Rental Price', default=0.0)
    monthly_rental_price = fields.Float(string='30-Day Rental Price', default=0.0)

    @api.constrains('daily_rental_price', 'weekly_rental_price', 'monthly_rental_price')
    def _check_rental_prices(self):
        for bicycle in self:
            if min(bicycle.daily_rental_price, bicycle.weekly_rental_price,
                   bicycle.monthly_rental_price) < 0:
                raise ValidationError(_('Rental prices cannot be negative.'))

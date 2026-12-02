# -*- coding: utf-8 -*-

from odoo import fields, models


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

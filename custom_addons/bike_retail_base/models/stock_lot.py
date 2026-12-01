from odoo import fields, models



class StockLot(models.Model):
    _inherit = 'stock.lot'


    bike_usage = fields.Selection(
        [("sale", "Vente"), ("rental", "Location")], 
        string="Usage du vélo",
    )

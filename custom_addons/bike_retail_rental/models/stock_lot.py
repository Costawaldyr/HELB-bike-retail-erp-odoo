from odoo import _, models
from odoo.exceptions import ValidationError


class StockLot(models.Model):
    _inherit = "stock.lot"

    def write(self, vals):
        if "bike_usage" in vals:
            changing = self.filtered(
                lambda lot: lot.bike_usage == "rental" and vals["bike_usage"] != "rental"
            )
            if changing and self.env["bike.rental"].sudo().search_count([
                ("bike_lot_id", "in", changing.ids),
                ("state", "in", ["confirmed", "in_progress", "to_inspect"]),
            ]):
                raise ValidationError(_(
                    "A bicycle assigned to an active rental cannot change its usage."
                ))
        return super().write(vals)

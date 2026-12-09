from odoo import _, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    def _action_done(self):
        # Check serials at delivery, where the actual physical bicycle is known.
        for line in self:
            if line.location_dest_id.usage != "customer":
                continue
            if not (line.move_id.sale_line_id or line.picking_id.pos_order_id
                    or line.picking_id.pos_session_id):
                continue
            if float_compare(line.quantity, 0, precision_rounding=line.product_uom_id.rounding) <= 0:
                continue
            lot = line.lot_id
            if not lot and line.lot_name:
                lot = self.env["stock.lot"].search([
                    ("name", "=", line.lot_name),
                    ("product_id", "=", line.product_id.id),
                    ("company_id", "in", [False, line.company_id.id]),
                ], limit=1)
            if lot.bike_usage == "rental":
                raise ValidationError(_(
                    "Bicycle %(serial)s is assigned to rental and cannot be delivered as a sale.",
                    serial=lot.name,
                ))
        return super()._action_done()

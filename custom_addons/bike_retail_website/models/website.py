from odoo import models


class Website(models.Model):
    _inherit = "website"

    def _get_product_available_qty(self, product, **kwargs):
        warehouse = kwargs.get("warehouse") or self.warehouse_id
        if warehouse and warehouse != self.warehouse_id:
            quantity = product.with_context(warehouse_id=warehouse.id).free_qty
        else:
            quantity = super()._get_product_available_qty(product, **kwargs)
        if product.tracking != "serial":
            return quantity
        lots = self.env["stock.lot"].sudo().search([
            ("product_id", "=", product.id),
            ("company_id", "in", [False, self.company_id.id]),
            ("bike_usage", "in", ["sale", "rental"]),
        ], limit=1)
        if not lots:
            return quantity
        if not warehouse:
            return 0
        quants = self.env["stock.quant"].sudo().search([
            ("product_id", "=", product.id),
            ("location_id", "child_of", warehouse.lot_stock_id.id),
            ("location_id.usage", "=", "internal"),
            ("company_id", "=", self.company_id.id),
            ("lot_id.bike_usage", "=", "sale"),
            ("lot_id.bike_state", "=", "available"),
        ])
        return max(0, min(quantity, sum(quants.mapped("available_quantity"))))

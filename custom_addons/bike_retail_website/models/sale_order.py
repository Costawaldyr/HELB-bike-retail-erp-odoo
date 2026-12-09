from odoo import models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _get_cart_and_free_qty(self, product, line=None):
        cart_qty, free_qty = super()._get_cart_and_free_qty(product, line=line)
        product = product or line.product_id
        if self.website_id:
            warehouse = self.warehouse_id if self.carrier_id.delivery_type == "in_store" else self.website_id.warehouse_id
            free_qty = min(free_qty, self.website_id._get_product_available_qty(product, warehouse=warehouse))
        return cart_qty, free_qty

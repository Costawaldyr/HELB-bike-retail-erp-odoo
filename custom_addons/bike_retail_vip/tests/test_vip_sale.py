from odoo.tests import tagged

from .test_vip import TestBikeVip


@tagged("post_install", "-at_install")
class TestVipSale(TestBikeVip):
    def test_existing_discount_and_reapplication(self):
        vip = self.env["res.partner"].create({"name": "VIP customer"})
        self._post_document(vip, 3100)
        regular = self.env["res.partner"].create({"name": "Regular customer"})
        product = self.env["product.product"].create({"name": "Test bicycle", "list_price": 100})
        order = self.env["sale.order"].create({"partner_id": vip.id})
        line = self.env["sale.order.line"].create({
            "order_id": order.id, "product_id": product.id,
            "product_uom_qty": 1, "price_unit": 100, "discount": 10,
        })
        self.assertAlmostEqual(line.discount, 10.9)
        line._apply_bike_vip_discount()
        self.assertAlmostEqual(line.discount, 10.9)
        line.product_uom_qty = 2
        self.assertAlmostEqual(line.discount, 10.9)
        line.write({"discount": 20})
        self.assertAlmostEqual(line.discount, 20.8)
        line.product_uom_qty = 3
        self.assertAlmostEqual(line.discount, 20.8)
        order.write({"partner_id": regular.id})
        self.assertAlmostEqual(line.discount, 20)
        order.write({"partner_id": vip.id})
        self.assertAlmostEqual(line.discount, 20.8)
        order.action_confirm()
        self.assertAlmostEqual(line.discount, 20.8)

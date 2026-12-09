from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestWebsiteBicycleStock(TransactionCase):
    def test_only_sale_bicycles_are_available(self):
        warehouse = self.env["stock.warehouse"].search([("company_id", "=", self.env.company.id)], limit=1)
        website = self.env["website"].search([("company_id", "=", self.env.company.id)], limit=1)
        website.warehouse_id = warehouse
        bike = self.env["product.product"].create({"name": "Test bicycle", "is_storable": True, "tracking": "serial"})
        for name, usage in [("SALE-001", "sale"), ("RENT-001", "rental")]:
            lot = self.env["stock.lot"].create({
                "name": name, "product_id": bike.id, "company_id": self.env.company.id,
                "bike_usage": usage,
            })
            self.env["stock.quant"]._update_available_quantity(bike, warehouse.lot_stock_id, 1, lot_id=lot)
        self.assertEqual(website._get_product_available_qty(bike), 1)
        order = self.env["sale.order"].create({"partner_id": self.env.user.partner_id.id, "website_id": website.id})
        self.assertEqual(order._get_cart_and_free_qty(bike)[1], 1)

        other_store = self.env["stock.warehouse"].create({"name": "Other store", "code": "OTH"})
        other_lot = self.env["stock.lot"].create({
            "name": "OTHER-RENT", "product_id": bike.id,
            "company_id": self.env.company.id, "bike_usage": "rental",
        })
        self.env["stock.quant"]._update_available_quantity(bike, other_store.lot_stock_id, 1, lot_id=other_lot)
        pickup_product = self.env["product.product"].create({"name": "Pickup", "type": "service"})
        pickup = self.env["delivery.carrier"].create({
            "name": "Other store pickup", "product_id": pickup_product.id,
            "delivery_type": "in_store", "warehouse_ids": [(6, 0, other_store.ids)],
        })
        order.carrier_id = pickup
        order.warehouse_id = other_store
        self.assertEqual(order._get_cart_and_free_qty(bike)[1], 0)

    def test_delivery_and_pickup_orders(self):
        import json

        company = self.env.company
        warehouse = self.env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
        website = self.env["website"].search([("company_id", "=", company.id)], limit=1)
        website.warehouse_id = warehouse
        customer = self.env["res.partner"].create({"name": "Test client", "email": "buyer@example.invalid"})
        product = self.env["product.product"].create({
            "name": "Test accessory", "is_storable": True, "list_price": 30,
        })
        self.env["stock.quant"]._update_available_quantity(product, warehouse.lot_stock_id, 4)
        service = self.env["product.product"].create({"name": "Test delivery", "type": "service"})
        carrier = self.env["delivery.carrier"].create({
            "name": "Home delivery test", "product_id": service.id, "delivery_type": "fixed", "fixed_price": 8,
            "is_published": True,
        })
        pickup = self.env["delivery.carrier"].create({
            "name": "Store pickup test", "product_id": service.id, "delivery_type": "in_store",
            "warehouse_ids": [(6, 0, warehouse.ids)], "is_published": True,
        })
        for method, fee in ((carrier, 8), (pickup, 0)):
            order = self.env["sale.order"].create({"partner_id": customer.id, "website_id": website.id})
            order._cart_update(product_id=product.id, add_qty=1)
            order.set_delivery_line(method, fee)
            if method == pickup:
                order._set_pickup_location(json.dumps({
                    "id": warehouse.id, "name": "Test store", "street": "Rue de test 1",
                    "city": "Bruxelles", "zip_code": "1000", "country_code": "BE",
                }))
                self.assertEqual(order.warehouse_id, warehouse)
            self.assertEqual(order._get_cart_and_free_qty(product)[0], 1)
            self.assertEqual(order.carrier_id, method)
            self.assertEqual(sum(order.order_line.filtered("is_delivery").mapped("price_unit")), fee)
            order._check_cart_is_ready_to_be_paid()
            order.action_confirm()
            self.assertEqual(order.state, "sale")

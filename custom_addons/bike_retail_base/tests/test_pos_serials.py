from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPosSerials(TransactionCase):
    def test_bicycle_serial_before_payment(self):
        product = self.env["product.product"].create({
            "name": "Serial bicycle", "is_storable": True, "tracking": "serial",
        })
        sale = self.env["stock.lot"].create({
            "name": "SALE-001", "product_id": product.id,
            "company_id": self.env.company.id, "bike_usage": "sale",
        })
        rental = sale.copy({"name": "RENT-001", "bike_usage": "rental"})
        orders = self.env["pos.order"]
        line = {"product_id": product.id, "qty": 1, "serials": [sale.name]}
        self.assertTrue(orders.check_bike_serials_before_payment([line], self.env.company.id))
        for serials in ([rental.name], [], ["UNKNOWN"]):
            with self.assertRaises(ValidationError):
                orders.check_bike_serials_before_payment([{**line, "serials": serials}], self.env.company.id)
        with self.assertRaises(ValidationError):
            orders.check_bike_serials_before_payment(
                [{**line, "qty": 2, "serials": [sale.name, sale.name]}], self.env.company.id,
            )
        sale2 = sale.copy({"name": "SALE-002"})
        self.assertTrue(orders.check_bike_serials_before_payment(
            [{**line, "qty": 2, "serials": [sale.name, sale2.name]}], self.env.company.id,
        ))
        self.assertTrue(orders.check_bike_serials_before_payment([{**line, "qty": -1, "serials": []}], self.env.company.id))

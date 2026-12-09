from odoo.tests import TransactionCase, tagged
from odoo.tests.common import new_test_user
from odoo.exceptions import AccessError


@tagged("post_install", "-at_install")
class TestBikeVip(TransactionCase):
    def _post_document(self, partner, amount, move_type="out_invoice"):
        move = self.env["account.move"].create({
            "move_type": move_type,
            "partner_id": partner.id,
            "invoice_line_ids": [(0, 0, {
                "name": "VIP test", "quantity": 1, "price_unit": amount,
                "tax_ids": [(5, 0, 0)],
            })],
        })
        move.action_post()
        return move

    def test_strict_threshold_and_credit_note(self):
        self.env.company.bike_vip_threshold = 3000
        partner = self.env["res.partner"].create({"name": "VIP test customer"})
        self.assertFalse(partner.bike_is_vip)
        self._post_document(partner, 2999.99)
        self.assertFalse(partner.bike_is_vip)
        self._post_document(partner, 0.01)
        self.assertEqual(partner.bike_vip_spend, 3000)
        self.assertFalse(partner.bike_is_vip)
        self._post_document(partner, 0.01)
        self.assertTrue(partner.bike_is_vip)
        self._post_document(partner, 0.01, move_type="out_refund")
        self.assertEqual(partner.bike_vip_spend, 3000)
        self.assertFalse(partner.bike_is_vip)

    def test_commercial_partner_includes_child_contact(self):
        company = self.env["res.partner"].create({"name": "VIP test company", "is_company": True})
        contact = self.env["res.partner"].create({"name": "VIP test contact", "parent_id": company.id})
        self._post_document(contact, 3100)
        self.assertTrue(company.bike_is_vip)
        self.assertTrue(contact.bike_is_vip)

    def test_threshold_change_and_sales_visibility(self):
        partner = self.env["res.partner"].create({"name": "VIP visibility customer"})
        self._post_document(partner, 3100)
        self.assertTrue(partner.bike_is_vip)
        self.env.company.bike_vip_threshold = 3200
        self.assertFalse(partner.bike_is_vip)
        seller = new_test_user(
            self.env, login="bike_vip_test_seller", email="vip-seller@example.invalid",
            groups="base.group_user",
        )
        self.assertFalse(partner.with_user(seller).bike_is_vip)
        with self.assertRaises(AccessError):
            partner.with_user(seller).read(["bike_vip_spend"])

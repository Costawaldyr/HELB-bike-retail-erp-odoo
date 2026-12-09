from datetime import datetime, timedelta
from urllib.parse import urlencode

from lxml import html

from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import HttpCase, tagged
from odoo.tests.common import new_test_user


@tagged("post_install", "-at_install")
class TestOnlineRental(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        fixture_env = cls.env["res.users"].with_context(no_reset_password=True).env
        cls.service = new_test_user(
            fixture_env, login="rental_web_service_test", password="service-test",
            groups="base.group_user,bike_retail_base.group_bike_salesperson",
        )
        cls.mechanic = new_test_user(
            fixture_env, login="rental_web_mechanic_test",
            groups="base.group_user,bike_retail_base.group_bike_mechanic",
        )
        cls.accountant = new_test_user(
            fixture_env, login="rental_web_accountant_test",
            groups="base.group_user,bike_retail_base.group_bike_salesperson,account.group_account_invoice",
        )
        cls.customer_a = new_test_user(
            fixture_env, login="rental_web_customer_a", password="customer-a",
            groups="base.group_portal", tz="UTC",
        )
        cls.customer_b = new_test_user(
            fixture_env, login="rental_web_customer_b", password="customer-b",
            groups="base.group_portal", tz="UTC",
        )
        cls.website = cls.env["website"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.store = cls.env["stock.warehouse"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.store.bike_rental_online = True
        cls.env.company.bike_rental_web_service_user_id = cls.service
        product = cls.env["product.product"].create({
            "name": "Online rental test bicycle", "is_storable": True, "tracking": "serial",
        })
        cls.bike = cls.env["stock.lot"].create({
            "name": "WEB-RENTAL-TEST-001", "product_id": product.id,
            "company_id": cls.env.company.id, "bike_usage": "rental", "daily_rental_price": 25,
        })
        cls.env["stock.quant"]._update_available_quantity(product, cls.store.lot_stock_id, 1, lot_id=cls.bike)
        cls.start = fields.Datetime.now().replace(second=0, microsecond=0) + timedelta(days=120)
        cls.end = cls.start + timedelta(days=2)

    def _values(self):
        return {
            "store_id": str(self.store.id), "bicycle_id": str(self.bike.id),
            "start": self.start.strftime("%Y-%m-%dT%H:%M"),
            "end": self.end.strftime("%Y-%m-%dT%H:%M"),
        }

    def test_booking_uses_counter_rules_and_customer_identity(self):
        rentals = self.env["bike.rental"].with_user(self.customer_a)
        available = rentals._website_available_bicycles(self.website, self.store, self.start, self.end)
        self.assertIn(self.bike.id, [entry["id"] for entry in available])
        rental_id = rentals._website_create_reservation(
            self.website, self.store.id, self.bike.id, self.start, self.end,
        )
        rental = self.env["bike.rental"].browse(rental_id)
        self.assertEqual(rental.customer_id, self.customer_a.partner_id)
        self.assertEqual(rental.website_request_user_id, self.customer_a)
        self.assertEqual(rental.state, "confirmed")
        self.assertEqual(rental.total_price, 50)
        self.assertTrue(rental.pricing_frozen)
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            rentals.search([])
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.env["bike.rental"].with_user(self.customer_b)._website_create_reservation(
                self.website, self.store.id, self.bike.id, self.start, self.end,
            )
        counter = self.env["bike.rental"].with_user(self.service).create({
            "customer_id": self.customer_b.partner_id.id, "bike_lot_id": self.bike.id,
            "pickup_warehouse_id": self.store.id, "start_date": self.start, "end_date": self.end,
        })
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            counter.action_confirm()

    def test_disabled_store_and_sale_bicycle_are_rejected(self):
        rentals = self.env["bike.rental"].with_user(self.customer_a)
        self.store.bike_rental_online = False
        with self.assertRaises(ValidationError):
            rentals._website_create_reservation(self.website, self.store.id, self.bike.id, self.start, self.end)
        self.store.bike_rental_online = True
        self.bike.bike_usage = "sale"
        with self.assertRaises(ValidationError):
            rentals._website_create_reservation(self.website, self.store.id, self.bike.id, self.start, self.end)
        self.bike.bike_usage = "rental"
        self.bike.daily_rental_price = 0
        self.assertNotIn(self.bike.id, [entry["id"] for entry in rentals._website_available_bicycles(
            self.website, self.store, self.start, self.end,
        )])
        with self.assertRaises(ValidationError):
            rentals._website_create_reservation(self.website, self.store.id, self.bike.id, self.start, self.end)

    def test_counter_reservation_is_not_available_online(self):
        counter = self.env["bike.rental"].with_user(self.service).create({
            "customer_id": self.customer_b.partner_id.id, "bike_lot_id": self.bike.id,
            "pickup_warehouse_id": self.store.id, "start_date": self.start, "end_date": self.end,
        })
        counter.action_confirm()
        rentals = self.env["bike.rental"].with_user(self.customer_a)
        self.assertNotIn(self.bike.id, [entry["id"] for entry in rentals._website_available_bicycles(
            self.website, self.store, self.start, self.end,
        )])
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            rentals._website_create_reservation(self.website, self.store.id, self.bike.id, self.start, self.end)

    def test_service_configuration_and_date_limits(self):
        rentals = self.env["bike.rental"].with_user(self.customer_a)
        self.env.company.bike_rental_web_service_user_id = False
        with self.assertRaises(ValidationError):
            rentals._website_validate_request(self.website, self.store.id, self.start, self.end)
        self.env.company.bike_rental_web_service_user_id = self.service
        with self.assertRaises(ValidationError):
            rentals._website_validate_request(self.website, self.store.id, self.start, self.start + timedelta(days=367))
        with self.assertRaises(ValidationError):
            rentals._website_validate_request(self.website, self.store.id, self.end, self.start)

    def test_form_booking_and_private_detail(self):
        self.authenticate(self.customer_a.login, "customer-a")
        values = self._values()
        response = self.url_open("/location/velos?" + urlencode({k: values[k] for k in ("store_id", "start", "end")}))
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bike.name, response.text)
        tree = html.fromstring(response.content)
        token = tree.xpath('//form[@action="/location/velos/reserver"]/input[@name="csrf_token"]/@value')[0]
        response = self.url_open("/location/velos/reserver", data={**values, "csrf_token": token}, allow_redirects=False)
        self.assertEqual(response.status_code, 303)
        location = response.headers["Location"]
        self.assertIn("/my/bike-rentals/", location)
        self.assertEqual(self.url_open(location).status_code, 200)
        duplicate = self.url_open("/location/velos/reserver", data={**values, "csrf_token": token})
        self.assertEqual(duplicate.status_code, 200)
        self.assertIn("ne peut pas être confirmée", duplicate.text)
        # Two logins sharing a contact still cannot browse each other's online reservations.
        self.customer_b.partner_id = self.customer_a.partner_id
        self.authenticate(self.customer_b.login, "customer-b")
        self.assertEqual(self.url_open(location).status_code, 404)
        self.assertNotIn(self.bike.name, self.url_open("/my/bike-rentals").text)

    def test_csrf_and_anonymous_access(self):
        self.authenticate(None, None)
        self.assertIn(self.url_open("/location/velos", allow_redirects=False).status_code, (302, 303))
        self.authenticate(self.customer_a.login, "customer-a")
        self.assertEqual(self.url_open("/location/velos/reserver", data=self._values(), allow_redirects=False).status_code, 400)

    def test_nonexistent_and_ambiguous_local_times_are_rejected(self):
        self.customer_a.tz = "Europe/Brussels"
        self.authenticate(self.customer_a.login, "customer-a")
        year = fields.Datetime.now().year + 1
        for month in (3, 10):
            last_day = datetime(year, month, 31)
            last_sunday = last_day - timedelta(days=(last_day.weekday() + 1) % 7)
            params = {
                "store_id": str(self.store.id),
                "start": last_sunday.strftime("%Y-%m-%dT02:30"),
                "end": last_sunday.strftime("%Y-%m-%dT04:00"),
            }
            response = self.url_open("/location/velos?" + urlencode(params))
            self.assertEqual(response.status_code, 200)
            self.assertIn("Vérifiez le magasin et les dates", response.text)

    def test_online_booking_through_return_and_draft_invoice(self):
        self.authenticate(self.customer_a.login, "customer-a")
        values = self._values()
        response = self.url_open("/location/velos?" + urlencode({k: values[k] for k in ("store_id", "start", "end")}))
        token = html.fromstring(response.content).xpath(
            '//form[@action="/location/velos/reserver"]/input[@name="csrf_token"]/@value'
        )[0]
        response = self.url_open("/location/velos/reserver", data={**values, "csrf_token": token}, allow_redirects=False)
        self.assertEqual(response.status_code, 303)
        rental_id = int(response.headers["Location"].rstrip("/").split("/")[-1])
        self.env.invalidate_all()
        rental = self.env["bike.rental"].browse(rental_id)
        self.assertEqual(rental.customer_id, self.customer_a.partner_id)
        seller_rental = rental.with_user(self.service)
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        inspections.create({"rental_id": rental.id, "inspection_type": "departure", "result": "passed"})
        seller_rental.action_start_rental()
        seller_rental.action_register_return()
        inspections.create({"rental_id": rental.id, "inspection_type": "return", "result": "passed"})
        rental.with_user(self.mechanic).action_validate_inspection()
        self.assertEqual(rental.state, "done")
        product = self.env["product.product"].create({
            "name": "Online rental service", "type": "service", "sale_ok": True,
            "taxes_id": [(5, 0, 0)],
        })
        seller_rental.write({"service_product_id": product.id})
        invoice_id = rental.with_user(self.accountant).action_create_draft_invoice()["res_id"]
        invoice = self.env["account.move"].browse(invoice_id)
        self.assertEqual(invoice.state, "draft")
        self.assertEqual(invoice.bike_rental_id, rental)
        self.assertEqual(invoice.amount_total, 50)

    def test_online_booking_with_damage_and_recorded_deposit_payments(self):
        self.authenticate(self.customer_a.login, "customer-a")
        values = self._values()
        response = self.url_open("/location/velos?" + urlencode({k: values[k] for k in ("store_id", "start", "end")}))
        token = html.fromstring(response.content).xpath(
            '//form[@action="/location/velos/reserver"]/input[@name="csrf_token"]/@value'
        )[0]
        response = self.url_open("/location/velos/reserver", data={**values, "csrf_token": token}, allow_redirects=False)
        self.assertEqual(response.status_code, 303)
        rental_id = int(response.headers["Location"].rstrip("/").split("/")[-1])
        self.env.invalidate_all()
        rental = self.env["bike.rental"].browse(rental_id)
        seller_rental = rental.with_user(self.service)
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        inspections.create({"rental_id": rental.id, "inspection_type": "departure", "result": "passed"})
        seller_rental.action_start_rental()
        seller_rental.action_register_return()
        failed = inspections.create({"rental_id": rental.id, "inspection_type": "return", "result": "failed"})

        journal = self.env["account.journal"].search([
            ("company_id", "=", self.env.company.id), ("type", "=", "cash"),
        ], limit=1)
        self.assertTrue(journal)
        links = self.env["bike.rental.deposit.payment"].with_user(self.accountant)
        for payment_type, amount in (("inbound", 100), ("outbound", 40)):
            payment = self.env["account.payment"].create({
                "partner_id": rental.customer_id.id, "partner_type": "customer",
                "payment_type": payment_type, "amount": amount, "journal_id": journal.id,
            })
            payment.action_post()
            links.create({"rental_id": rental.id, "payment_id": payment.id})
        financial_rental = rental.with_user(self.accountant)
        self.assertEqual(financial_rental.deposit_linked_incoming, 100)
        self.assertEqual(financial_rental.deposit_linked_outgoing, 40)

        service = self.env["product.product"].create({
            "name": "Damage service", "type": "service", "sale_ok": True, "taxes_id": [(5, 0, 0)],
        })
        wizard = self.env["bike.rental.damage.invoice.wizard"].with_user(self.accountant).create({
            "rental_id": rental.id, "inspection_id": failed.id, "product_id": service.id,
            "description": "Damage assessment example", "amount": 40,
        })
        invoice = self.env["account.move"].browse(wizard.action_prepare_invoice()["res_id"])
        self.assertEqual(invoice.state, "draft")
        self.assertEqual(invoice.bike_rental_damage_inspection_id, failed)
        self.assertEqual(invoice.amount_total, 40)
        self.assertFalse(financial_rental.deposit_links_need_review)

        maintenance = self.env["maintenance.request"].browse(failed.action_open_maintenance()["res_id"])
        maintenance.stage_id = self.env.ref("maintenance.stage_3")
        inspections.create({"rental_id": rental.id, "inspection_type": "return", "result": "passed"})
        rental.with_user(self.mechanic).action_validate_inspection()
        self.assertEqual(rental.state, "done")

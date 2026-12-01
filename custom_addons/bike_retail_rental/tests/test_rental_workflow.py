from lxml import etree

from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import Form, TransactionCase, tagged
from odoo.tests.common import new_test_user


@tagged("post_install", "-at_install")
class TestRentalWorkflow(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        fixture_env = cls.env["res.users"].with_context(no_reset_password=True).env
        cls.seller = new_test_user(
            fixture_env,
            login="bike_rental_test_seller",
            email="seller@example.invalid",
            groups="base.group_user,bike_retail_base.group_bike_salesperson",
        )
        cls.mechanic = new_test_user(
            fixture_env,
            login="bike_rental_test_mechanic",
            email="mechanic@example.invalid",
            groups="base.group_user,bike_retail_base.group_bike_mechanic",
        )
        cls.workshop_colleague = new_test_user(
            fixture_env,
            login="bike_rental_test_workshop_colleague",
            email="workshop@example.invalid",
            groups="base.group_user,bike_retail_base.group_bike_mechanic",
        )
        cls.stock_user = new_test_user(
            fixture_env,
            login="bike_rental_test_stock_user",
            email="stock@example.invalid",
            groups="base.group_user,stock.group_stock_user",
        )
        cls.customer = cls.env["res.partner"].create({"name": "Rental test customer"})
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.env.company.id)], limit=1
        )
        product = cls.env["product.product"].create({
            "name": "Rental test bike",
            "is_storable": True,
            "tracking": "serial",
        })
        cls.bike = cls.env["stock.lot"].create({
            "name": "RENTAL-TEST-001",
            "product_id": product.id,
            "company_id": cls.env.company.id,
            "bike_usage": "rental",
        })
        cls.env["stock.quant"]._update_available_quantity(
            product, cls.warehouse.lot_stock_id, 1, lot_id=cls.bike
        )
        cls.rentals = cls.env["bike.rental"].with_user(cls.seller)

    def _booking_values(self, **overrides):
        return {
            "customer_id": self.customer.id,
            "bike_lot_id": self.bike.id,
            "pickup_warehouse_id": self.warehouse.id,
            "start_date": "2030-01-10 09:00:00",
            "end_date": "2030-01-10 17:00:00",
            **overrides,
        }

    def test_return_requires_a_passed_inspection(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        with self.assertRaises(UserError), self.env.cr.savepoint():
            rental.action_register_return()

        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        inspections.create({
            "rental_id": rental.id, "inspection_type": "departure", "result": "passed",
        })
        rental.action_start_rental()
        rental.action_register_return()
        self.assertEqual(rental.state, "to_inspect")

        mechanic_rental = rental.with_user(self.mechanic)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            mechanic_rental.action_validate_inspection()
        inspections.create({"rental_id": rental.id, "result": "passed"})
        mechanic_rental.action_validate_inspection()
        self.assertEqual(rental.state, "done")

    def test_failed_return_keeps_bike_unavailable_until_repaired_and_rechecked(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        inspections.create({
            "rental_id": rental.id, "inspection_type": "departure", "result": "passed",
        })
        rental.action_start_rental()
        rental.action_register_return()

        failed = inspections.create({"rental_id": rental.id, "result": "failed"})
        return_values = {"rental_id": rental.id, "result": "passed"}
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            inspections.create(return_values)
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            failed.with_user(self.seller).action_open_maintenance()

        request_id = failed.action_open_maintenance()["res_id"]
        self.assertEqual(failed.action_open_maintenance()["res_id"], request_id)
        request = failed.maintenance_request_id
        self.assertEqual(request.id, request_id)
        self.assertIn(self.bike.name, request.name)
        self.assertFalse(self.mechanic.has_group("stock.group_stock_user"))
        self.assertTrue(request.with_user(self.workshop_colleague).has_access("write"))
        self.assertFalse(request.with_user(self.seller).has_access("read"))
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            inspections.create(return_values)

        request.stage_id = self.env.ref("maintenance.stage_4")
        self.assertTrue(request.done)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            inspections.create(return_values)

        request.stage_id = self.env.ref("maintenance.stage_3")
        follow_up = self.rentals.create(self._booking_values(
            start_date="2030-01-12 09:00:00",
            end_date="2030-01-12 17:00:00",
        ))
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            follow_up.action_confirm()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            rental.with_user(self.mechanic).action_validate_inspection()

        inspections.create(return_values)
        rental.with_user(self.mechanic).action_validate_inspection()
        follow_up.action_confirm()
        self.assertEqual(rental.state, "done")
        self.assertEqual(follow_up.state, "confirmed")

    def test_handover_requires_a_passed_departure_inspection(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            inspections.create({"rental_id": rental.id, "result": "passed"})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            rental.action_start_rental()
        departure = {"rental_id": rental.id, "inspection_type": "departure"}
        inspections.create({**departure, "result": "failed"})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            rental.action_start_rental()
        inspections.create({**departure, "result": "passed"})
        rental.action_start_rental()
        self.assertEqual(rental.state, "in_progress")

    def test_mechanic_form_selects_inspection_type_for_the_current_state(self):
        rental = self.rentals.create(self._booking_values())
        mechanic_rental = rental.with_user(self.mechanic)
        view = "bike_retail_rental.view_bike_rental_form"

        rental.action_confirm()
        with Form(mechanic_rental, view=view) as form:
            with form.inspection_ids.new() as inspection:
                inspection.result = "passed"
        self.assertEqual(mechanic_rental.inspection_ids.inspection_type, "departure")

        rental.action_start_rental()
        rental.action_register_return()
        with Form(mechanic_rental, view=view) as form:
            with form.inspection_ids.new() as inspection:
                inspection.result = "passed"
        self.assertEqual(
            set(mechanic_rental.inspection_ids.mapped("inspection_type")),
            {"departure", "return"},
        )

    def test_booking_access_matches_retail_roles(self):
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.rentals.with_user(self.stock_user).create(self._booking_values())
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.rentals.with_user(self.mechanic).create(self._booking_values())

        rental = self.rentals.create(self._booking_values())
        self.assertEqual(rental.state, "draft")
        self.assertTrue(self.bike.with_user(self.seller).has_access("read"))
        self.assertFalse(self.bike.with_user(self.seller).has_access("write"))
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            rental.with_user(self.mechanic).action_confirm()

    def test_overlapping_booking_is_rejected(self):
        first = self.rentals.create(self._booking_values())
        first.action_confirm()
        overlapping = self.rentals.create(self._booking_values(
            start_date="2030-01-10 16:00:00",
            end_date="2030-01-11 12:00:00",
        ))
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            overlapping.action_confirm()
        self.assertEqual(overlapping.state, "draft")
        adjacent = self.rentals.create(self._booking_values(
            start_date="2030-01-10 17:00:00",
            end_date="2030-01-11 12:00:00",
        ))
        adjacent.action_confirm()
        self.assertEqual(adjacent.state, "confirmed")

    def test_booking_requires_valid_dates_a_rental_bike_and_pickup_stock(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.rentals.create(self._booking_values(end_date="2030-01-10 08:00:00"))

        sale_bike = self.bike.copy({"name": "RENTAL-TEST-SALE", "bike_usage": "sale"})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.rentals.create(self._booking_values(bike_lot_id=sale_bike.id))

        empty_warehouse = self.env["stock.warehouse"].create({
            "name": "Rental test store without stock",
            "code": "RTST",
        })
        rental = self.rentals.create(self._booking_values(pickup_warehouse_id=empty_warehouse.id))
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            rental.action_confirm()

    def test_seller_form_offers_return_only_after_handover(self):
        view = self.env.ref("bike_retail_rental.view_bike_rental_form")
        seller_form = etree.fromstring(self.rentals.get_view(view.id, "form")["arch"])
        return_button = seller_form.find(".//button[@name='action_register_return']")
        self.assertIsNotNone(return_button)
        self.assertEqual(return_button.get("invisible"), "state != 'in_progress'")
        statusbar = seller_form.find(".//field[@name='state'][@widget='statusbar']")
        self.assertIn("confirmed", statusbar.get("statusbar_visible").split(","))

        mechanic_view = self.rentals.with_user(self.mechanic).get_view(view.id, "form")
        mechanic_form = etree.fromstring(mechanic_view["arch"])
        self.assertIsNone(mechanic_form.find(".//button[@name='action_register_return']"))

from datetime import datetime, timedelta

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
        cls.invoice_user = new_test_user(
            fixture_env,
            login="bike_rental_test_invoice_user",
            email="invoice@example.invalid",
            groups="base.group_user,bike_retail_base.group_bike_salesperson,account.group_account_invoice",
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

    def test_cancellation_releases_the_time_slot(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        rental.action_cancel()
        self.assertEqual(rental.state, "cancelled")
        replacement = self.rentals.create(self._booking_values())
        replacement.action_confirm()
        self.assertEqual(replacement.state, "confirmed")

    def test_late_return_blocks_next_handover_until_inspection(self):
        first = self.rentals.create(self._booking_values())
        first.action_confirm()
        next_rental = self.rentals.create(self._booking_values(
            start_date="2030-01-10 17:00:00", end_date="2030-01-11 17:00:00",
        ))
        next_rental.action_confirm()
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        inspections.create({"rental_id": first.id, "inspection_type": "departure", "result": "passed"})
        first.action_start_rental()
        inspections.create({"rental_id": next_rental.id, "inspection_type": "departure", "result": "passed"})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            next_rental.action_start_rental()
        with self.assertRaises(UserError), self.env.cr.savepoint():
            first.action_cancel()
        first.action_register_return()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            next_rental.action_start_rental()
        inspections.create({"rental_id": first.id, "inspection_type": "return", "result": "passed"})
        first.with_user(self.mechanic).action_validate_inspection()
        next_rental.action_start_rental()
        self.assertEqual(next_rental.state, "in_progress")

    def test_draft_invoice_is_linked_and_does_not_record_deposit(self):
        service = self.env["product.product"].create({
            "name": "Test rental service", "type": "service", "sale_ok": True,
            "taxes_id": [(5, 0, 0)],
        })
        self.bike.daily_rental_price = 25
        rental = self.rentals.create(self._booking_values(
            service_product_id=service.id, deposit_expected=100,
        ))
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            rental.action_create_draft_invoice()
        rental.action_confirm()
        invoice_action = rental.with_user(self.invoice_user).action_create_draft_invoice()
        invoice = self.env["account.move"].browse(invoice_action["res_id"])
        self.assertEqual(invoice.state, "draft")
        self.assertEqual(invoice.bike_rental_id, rental)
        self.assertEqual(invoice.partner_id, self.customer)
        self.assertEqual(invoice.invoice_line_ids.price_unit, 25)
        self.assertEqual(invoice.amount_total, 25)
        self.assertEqual(rental.deposit_expected, 100)
        with self.assertRaises(UserError), self.env.cr.savepoint():
            rental.with_user(self.invoice_user).action_create_draft_invoice()
        with self.assertRaises(UserError), self.env.cr.savepoint():
            rental.write({"service_product_id": False})
        invoice.button_cancel()
        replacement = rental.with_user(self.invoice_user).action_create_draft_invoice()
        self.assertNotEqual(invoice.id, replacement["res_id"])

    def test_invoice_requires_confirmed_rental_and_valid_inputs(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.rentals.create(self._booking_values(deposit_expected=-1))
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.rentals.create(self._booking_values(service_product_id=self.bike.product_id.id))
        rental = self.rentals.create(self._booking_values())
        with self.assertRaises(UserError), self.env.cr.savepoint():
            rental.with_user(self.invoice_user).action_create_draft_invoice()
        rental.action_confirm()
        with self.assertRaises(UserError), self.env.cr.savepoint():
            rental.with_user(self.invoice_user).action_create_draft_invoice()
        service = self.env["product.product"].create({"name": "Late service choice", "type": "service"})
        rental.write({"service_product_id": service.id})
        invoice_action = rental.with_user(self.invoice_user).action_create_draft_invoice()
        self.assertTrue(invoice_action["res_id"])

    def test_deposit_payment_evidence_and_refund(self):
        rental = self.rentals.create(self._booking_values(deposit_expected=100))
        journal = self.env["account.journal"].search([
            ("company_id", "=", self.env.company.id), ("type", "=", "cash"),
        ], limit=1)
        self.assertTrue(journal)
        payments = self.env["account.payment"]
        incoming = payments.create({
            "partner_id": self.customer.id, "partner_type": "customer", "payment_type": "inbound",
            "amount": 100, "journal_id": journal.id,
        })
        links = self.env["bike.rental.deposit.payment"].with_user(self.invoice_user)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            links.create({"rental_id": rental.id, "payment_id": incoming.id})
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            links.with_user(self.seller).create({"rental_id": rental.id, "payment_id": incoming.id})
        incoming.action_post()
        link = links.create({"rental_id": rental.id, "payment_id": incoming.id})
        self.assertEqual(rental.with_user(self.invoice_user).deposit_linked_incoming, 100)
        self.assertFalse(rental.with_user(self.invoice_user).deposit_links_need_review)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            links.create({"rental_id": rental.id, "payment_id": incoming.id})
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            link.unlink()
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            link.write({"payment_id": incoming.id})

        refund = payments.create({
            "partner_id": self.customer.id, "partner_type": "customer", "payment_type": "outbound",
            "amount": 120, "journal_id": journal.id,
        })
        refund.action_post()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            links.create({"rental_id": rental.id, "payment_id": refund.id})
        partial = payments.create({
            "partner_id": self.customer.id, "partner_type": "customer", "payment_type": "outbound",
            "amount": 40, "journal_id": journal.id,
        })
        partial.action_post()
        links.create({"rental_id": rental.id, "payment_id": partial.id})
        self.assertEqual(rental.with_user(self.invoice_user).deposit_linked_outgoing, 40)
        self.assertEqual(rental.with_user(self.invoice_user).deposit_linked_balance, 60)
        incoming.action_cancel()
        self.assertTrue(rental.with_user(self.invoice_user).deposit_links_need_review)
        self.assertEqual(rental.with_user(self.invoice_user).deposit_linked_incoming, 0)

    def test_deposit_link_rejects_another_customer(self):
        rental = self.rentals.create(self._booking_values())
        other = self.env["res.partner"].create({"name": "Other deposit customer"})
        journal = self.env["account.journal"].search([
            ("company_id", "=", self.env.company.id), ("type", "=", "cash"),
        ], limit=1)
        payment = self.env["account.payment"].create({
            "partner_id": other.id, "partner_type": "customer", "payment_type": "inbound",
            "amount": 100, "journal_id": journal.id,
        })
        payment.action_post()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.env["bike.rental.deposit.payment"].with_user(self.invoice_user).create({
                "rental_id": rental.id, "payment_id": payment.id,
            })

    def test_deposit_link_requires_review_if_payment_is_used_for_an_invoice(self):
        rental = self.rentals.create(self._booking_values())
        journal = self.env["account.journal"].search([
            ("company_id", "=", self.env.company.id), ("type", "=", "cash"),
        ], limit=1)
        payment = self.env["account.payment"].create({
            "partner_id": self.customer.id, "partner_type": "customer", "payment_type": "inbound",
            "amount": 100, "journal_id": journal.id,
        })
        payment.action_post()
        self.env["bike.rental.deposit.payment"].with_user(self.invoice_user).create({
            "rental_id": rental.id, "payment_id": payment.id,
        })
        invoice = self.env["account.move"].create({
            "move_type": "out_invoice", "partner_id": self.customer.id,
            "invoice_line_ids": [(0, 0, {"name": "Other invoice", "quantity": 1,
                                          "price_unit": 100, "tax_ids": [(5, 0, 0)]})],
        })
        invoice.action_post()
        (invoice.line_ids + payment.move_id.line_ids).filtered(
            lambda line: line.account_id.account_type == "asset_receivable" and not line.reconciled
        ).reconcile()
        self.env.invalidate_all()
        self.assertTrue(rental.with_user(self.invoice_user).deposit_links_need_review)
        self.assertEqual(rental.with_user(self.invoice_user).deposit_linked_incoming, 0)

    def test_damage_invoice_is_a_separate_draft_linked_to_failed_return(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        inspections = self.env["bike.rental.inspection"].with_user(self.mechanic)
        departure = inspections.create({
            "rental_id": rental.id, "inspection_type": "departure", "result": "passed",
        })
        rental.action_start_rental()
        rental.action_register_return()
        failed = inspections.create({"rental_id": rental.id, "inspection_type": "return", "result": "failed"})
        service = self.env["product.product"].create({
            "name": "Test damage service", "type": "service", "sale_ok": True, "taxes_id": [(5, 0, 0)],
        })
        values = {"rental_id": rental.id, "inspection_id": failed.id, "product_id": service.id,
                  "amount": 75, "description": "Damaged wheel"}
        wizard_model = self.env["bike.rental.damage.invoice.wizard"]
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            wizard_model.with_user(self.seller).create(values)
        wizard = wizard_model.with_user(self.invoice_user).create(values)
        invoice = self.env["account.move"].browse(wizard.action_prepare_invoice()["res_id"])
        self.assertEqual(invoice.state, "draft")
        self.assertEqual(invoice.bike_rental_id, rental)
        self.assertEqual(invoice.bike_rental_damage_inspection_id, failed)
        self.assertEqual(invoice.amount_total, 75)
        self.assertFalse(rental.with_user(self.invoice_user).deposit_payment_link_ids)
        with self.assertRaises(UserError), self.env.cr.savepoint():
            wizard.action_prepare_invoice()

        rental.write({"service_product_id": service.id})
        rental_invoice = self.env["account.move"].browse(
            rental.with_user(self.invoice_user).action_create_draft_invoice()["res_id"]
        )
        self.assertNotEqual(invoice, rental_invoice)
        self.assertFalse(rental_invoice.bike_rental_damage_inspection_id)
        invalid = wizard_model.with_user(self.invoice_user).create({**values, "inspection_id": departure.id})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            invalid.action_prepare_invoice()

    def test_rental_rates_choose_cheapest_combination(self):
        self.bike.write({
            "daily_rental_price": 20,
            "weekly_rental_price": 100,
            "monthly_rental_price": 320,
        })
        start = datetime(2030, 1, 10, 9)
        for days, expected in [(1, 20), (7, 100), (8, 120), (30, 320), (31, 340)]:
            rental = self.rentals.create(self._booking_values(
                start_date=start, end_date=start + timedelta(days=days),
            ))
            self.assertEqual(rental.duration, days)
            self.assertEqual(rental.total_price, expected)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.bike.write({"weekly_rental_price": -1})

    def test_confirmed_rental_keeps_agreed_prices(self):
        self.bike.write({"daily_rental_price": 20, "weekly_rental_price": 100})
        rental = self.rentals.create(self._booking_values(
            end_date="2030-01-18 09:00:00",
        ))
        rental.action_confirm()
        self.assertEqual(rental.total_price, 120)
        self.bike.write({"daily_rental_price": 50, "weekly_rental_price": 250})
        self.assertEqual(rental.total_price, 120)
        self.assertEqual(rental.daily_price, 20)
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            rental.write({"agreed_daily_price": 1})

    def test_usage_cannot_change_while_a_rental_is_active(self):
        rental = self.rentals.create(self._booking_values())
        rental.action_confirm()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.bike.write({"bike_usage": "sale"})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.bike.write({"bike_usage": False})
        rental.action_cancel()
        self.bike.write({"bike_usage": "sale"})
        self.assertEqual(self.bike.bike_usage, "sale")

    def _sale_delivery(self, lot):
        order = self.env["sale.order"].create({
            "partner_id": self.customer.id,
            "warehouse_id": self.warehouse.id,
            "order_line": [(0, 0, {"product_id": lot.product_id.id, "product_uom_qty": 1})],
        })
        order.action_confirm()
        delivery = order.picking_ids
        delivery.action_assign()
        self.assertEqual(len(delivery.move_line_ids), 1)
        self.assertEqual(delivery.move_line_ids.lot_id, lot)
        delivery.move_line_ids.picked = True
        return delivery

    def test_sale_delivery_rejects_rental_bicycle(self):
        delivery = self._sale_delivery(self.bike)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            delivery.button_validate()
        self.assertNotEqual(delivery.state, "done")

    def test_sale_delivery_accepts_sale_bicycle(self):
        self.bike.write({"bike_usage": "sale"})
        delivery = self._sale_delivery(self.bike)
        delivery.button_validate()
        self.assertEqual(delivery.state, "done")

    def test_internal_transfer_allows_rental_bicycle(self):
        destination = self.env["stock.location"].create({
            "name": "Rental transfer test", "usage": "internal",
            "location_id": self.warehouse.view_location_id.id,
        })
        transfer = self.env["stock.picking"].create({
            "picking_type_id": self.warehouse.int_type_id.id,
            "location_id": self.warehouse.lot_stock_id.id,
            "location_dest_id": destination.id,
            "move_ids": [(0, 0, {
                "name": self.bike.product_id.name,
                "product_id": self.bike.product_id.id,
                "product_uom_qty": 1,
                "product_uom": self.bike.product_id.uom_id.id,
                "location_id": self.warehouse.lot_stock_id.id,
                "location_dest_id": destination.id,
            })],
        })
        transfer.action_confirm()
        transfer.action_assign()
        self.assertEqual(transfer.move_line_ids.lot_id, self.bike)
        transfer.move_line_ids.picked = True
        transfer.button_validate()
        self.assertEqual(transfer.state, "done")

    def test_second_hand_condition_and_documents_are_per_serial(self):
        other = self.bike.copy({"name": "RENTAL-TEST-SECOND", "bike_usage": "sale"})
        document = self.env["ir.attachment"].create({
            "name": "fiche-controle-demo.txt", "datas": "RG9jdW1lbnQgZmljdGlm",
            "res_model": "stock.lot", "res_id": self.bike.id,
        })
        self.bike.write({
            "is_second_hand_bike": True, "bike_condition": "good",
            "bike_document_ids": [(4, document.id)],
        })
        other.write({"is_second_hand_bike": True, "bike_condition": "needs_repair"})
        self.assertEqual(self.bike.product_id, other.product_id)
        self.assertEqual(self.bike.bike_condition, "good")
        self.assertEqual(other.bike_condition, "needs_repair")
        self.assertIn(document, self.bike.bike_document_ids)
        self.assertFalse(other.bike_document_ids)

    def test_booking_requires_valid_dates_a_rental_bike_and_pickup_stock(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.rentals.create(self._booking_values(end_date="2030-01-10 08:00:00"))

        draft = self.rentals.create(self._booking_values())
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            draft.write({"end_date": "2030-01-10 08:00:00"})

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
        self.assertIsNone(seller_form.find(".//button[@name='action_create_draft_invoice']"))
        invoice_view = self.rentals.with_user(self.invoice_user).get_view(view.id, "form")
        invoice_form = etree.fromstring(invoice_view["arch"])
        self.assertIsNotNone(invoice_form.find(".//button[@name='action_create_draft_invoice']"))

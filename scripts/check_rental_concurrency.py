"""Vérifie la concurrence sur les données de démo via odoo shell."""

from datetime import timedelta

from psycopg2.errors import LockNotAvailable, SerializationFailure

from odoo import api, fields
from odoo.tools import SQL


def check_concurrent_confirmations(env):
    demo = env["bike.rental"].search([("bike_lot_id.name", "=", "BS-DEMO-LOC-001")], limit=1)
    seller = env["res.users"].search([("login", "=", "bikeshopping-demo-vente")], limit=1)
    demo.ensure_one()
    seller.ensure_one()
    start = fields.Datetime.now() + timedelta(days=90)
    booking = {
        "bike_lot_id": demo.bike_lot_id.id,
        "pickup_warehouse_id": demo.pickup_warehouse_id.id,
        "customer_id": demo.customer_id.id,
        "start_date": start,
        "end_date": start + timedelta(days=1),
    }

    with env.registry.cursor() as first, env.registry.cursor() as second:
        first_booking = api.Environment(first, seller.id, {})["bike.rental"].create(booking.copy())
        second_booking = api.Environment(second, seller.id, {})["bike.rental"].create(booking.copy())
        first.execute("SET LOCAL lock_timeout = '2s'")
        first_booking.action_confirm()
        try:
            with second.savepoint():
                second.execute("SET LOCAL lock_timeout = '500ms'")
                second_booking.action_confirm()
        except LockNotAvailable:
            pass
        else:
            raise AssertionError("Deux confirmations ont pu traiter le même vélo en parallèle.")

        first.rollback()
        second_booking.action_confirm()
        second.rollback()
        print("Deux confirmations concurrentes : attente sur le vélo, puis reprise après abandon.")

    with env.registry.cursor() as first, env.registry.cursor() as second:
        stale_booking = api.Environment(second, seller.id, {})["bike.rental"].create(booking.copy())
        # Commit only a row version, with no change to the bicycle or the demo.
        first.execute(SQL("UPDATE stock_lot SET write_date = write_date WHERE id = %s", booking["bike_lot_id"]))
        first.commit()
        try:
            with second.savepoint():
                stale_booking.action_confirm()
        except SerializationFailure:
            pass
        else:
            raise AssertionError("Une ancienne transaction a pu confirmer sans relire la disponibilité.")
        second.rollback()
        print("Version devenue obsolète : PostgreSQL impose une nouvelle lecture.")

    with env.registry.cursor() as first, env.registry.cursor() as second:
        confirmed = api.Environment(first, seller.id, {})["bike.rental"].create(booking.copy())
        other_bike = api.Environment(second, env.uid, {})["stock.lot"].browse(booking["bike_lot_id"])
        confirmed.action_confirm()
        try:
            with second.savepoint():
                second.execute("SET LOCAL lock_timeout = '500ms'")
                other_bike.write({"bike_usage": "sale"})
        except LockNotAvailable:
            pass
        else:
            raise AssertionError("Le changement d'affectation a ignoré une confirmation en cours.")
        first.rollback()
        other_bike.write({"bike_usage": "sale"})
        second.rollback()
        print("Confirmation et changement d'affectation : attente, puis reprise après abandon.")

    with env.registry.cursor() as first, env.registry.cursor() as second:
        booking_to_confirm = api.Environment(second, seller.id, {})["bike.rental"].create(booking.copy())
        first_bike = api.Environment(first, env.uid, {})["stock.lot"].browse(booking["bike_lot_id"])
        first_bike.write({"bike_usage": "sale"})
        first_bike.flush_recordset(["bike_usage"])
        try:
            with second.savepoint():
                second.execute("SET LOCAL lock_timeout = '500ms'")
                booking_to_confirm.action_confirm()
        except LockNotAvailable:
            pass
        else:
            raise AssertionError("La confirmation a ignoré un changement d'affectation en cours.")
        first.rollback()
        booking_to_confirm.action_confirm()
        second.rollback()
        print("Changement d'affectation et confirmation : attente, puis reprise après abandon.")


check_concurrent_confirmations(env)

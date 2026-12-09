"""Vérifie les réservations web/comptoir en transactions annulées sur la base de démo."""

from datetime import timedelta

from psycopg2.errors import LockNotAvailable, SerializationFailure

from odoo import api, fields


def check_web_counter(env):
    website = env["website"].search([("company_id", "=", env.company.id)], limit=1)
    store = env["stock.warehouse"].search([("code", "=", "BDEMO"), ("company_id", "=", env.company.id)], limit=1)
    bike = env["stock.lot"].search([("name", "=", "BS-MOCK-CITY-01-LOC-001")], limit=1)
    seller = env["res.users"].search([("login", "=", "bikeshopping-demo-vente")], limit=1)
    if not website or not store or not bike or not seller or not store.bike_rental_online:
        raise RuntimeError("Configurer le magasin BDEMO, le compte de service et le catalogue fictif.")
    if not website.company_id.sudo().bike_rental_web_service_user_id:
        raise RuntimeError("Configurer le compte de service de location web sur la société.")
    start = fields.Datetime.now() + timedelta(days=180)
    end = start + timedelta(days=2)

    def counter(rental_env):
        return rental_env["bike.rental"].create({
            "customer_id": seller.partner_id.id, "bike_lot_id": bike.id,
            "pickup_warehouse_id": store.id, "start_date": start, "end_date": end,
        })

    def online(rental_env):
        return rental_env["bike.rental"]._website_create_reservation(
            rental_env["website"].browse(website.id), store.id, bike.id, start, end,
        )

    with env.registry.cursor() as first, env.registry.cursor() as second:
        web_env = api.Environment(first, seller.id, {})
        counter_env = api.Environment(second, seller.id, {})
        online(web_env)
        draft = counter(counter_env)
        try:
            with second.savepoint():
                second.execute("SET LOCAL lock_timeout = '500ms'")
                draft.action_confirm()
        except LockNotAvailable:
            pass
        else:
            raise AssertionError("Le comptoir a ignoré une confirmation web en cours.")
        first.rollback()
        draft.action_confirm()
        second.rollback()
        print("Web puis comptoir : attente sur le vélo, reprise après abandon.")

    with env.registry.cursor() as first, env.registry.cursor() as second:
        counter_env = api.Environment(first, seller.id, {})
        web_env = api.Environment(second, seller.id, {})
        counter(counter_env).action_confirm()
        try:
            with second.savepoint():
                second.execute("SET LOCAL lock_timeout = '500ms'")
                online(web_env)
        except LockNotAvailable:
            pass
        else:
            raise AssertionError("Le web a ignoré une confirmation comptoir en cours.")
        first.rollback()
        online(web_env)
        second.rollback()
        print("Comptoir puis web : attente sur le vélo, reprise après abandon.")

    with env.registry.cursor() as first, env.registry.cursor() as second:
        web_env = api.Environment(second, seller.id, {})
        # Fix the web request's snapshot before a concurrent committed row version.
        second.execute("SELECT id FROM stock_lot WHERE id = %s", (bike.id,))
        first.execute("UPDATE stock_lot SET write_date = write_date WHERE id = %s", (bike.id,))
        first.commit()
        try:
            with second.savepoint():
                online(web_env)
        except SerializationFailure:
            pass
        else:
            raise AssertionError("Une demande web obsolète a confirmé sans nouvelle lecture.")
        second.rollback()
        print("Version obsolète : PostgreSQL impose une nouvelle lecture à la demande web.")


check_web_counter(env)

"""Charge le scénario fictif sur une base de test via odoo shell."""

from datetime import timedelta

from odoo import Command, fields


DEMO_REFERENCE = "BIKESHOPPING-DEMO"


def validate_picking(picking):
    for move in picking.move_ids:
        if move.quantity != move.product_uom_qty:
            move.quantity = move.product_uom_qty
        move.picked = True
    picking.button_validate()
    if picking.state != "done":
        raise RuntimeError(f"Transfert à vérifier : {picking.name}")


def manufacture_and_transfer(env, bike, bom, central, store, serial_number, usage):
    lot = env["stock.lot"].create({
        "name": serial_number,
        "product_id": bike.id,
        "company_id": env.company.id,
        "bike_usage": usage,
    })
    production = env["mrp.production"].create({
        "product_id": bike.id,
        "product_qty": 1,
        "bom_id": bom.id,
        "picking_type_id": central.manu_type_id.id,
        "lot_producing_id": lot.id,
    })
    production.action_confirm()
    production.action_assign()
    production.qty_producing = 1
    production._set_qty_producing()
    production.move_raw_ids.picked = True
    production.button_mark_done()
    if production.state != "done":
        raise RuntimeError(f"Montage à vérifier : {production.name}")

    transfer = env["stock.picking"].create({
        "picking_type_id": central.int_type_id.id,
        "location_id": central.lot_stock_id.id,
        "location_dest_id": store.lot_stock_id.id,
        "origin": production.name,
        "move_ids": [Command.create({
            "name": bike.name,
            "product_id": bike.id,
            "product_uom_qty": 1,
            "product_uom": bike.uom_id.id,
            "location_id": central.lot_stock_id.id,
            "location_dest_id": store.lot_stock_id.id,
        })],
    })
    transfer.action_confirm()
    transfer.action_assign()
    if transfer.move_line_ids.lot_id != lot:
        raise RuntimeError(f"Numéro incorrect sur le transfert {transfer.name}")
    validate_picking(transfer)
    return lot, production, transfer


def load_demo(env):
    company = env.company
    existing = env["sale.order"].search([
        ("company_id", "=", company.id), ("client_order_ref", "=", DEMO_REFERENCE),
    ], limit=1)
    if existing:
        print(f"Scénario déjà chargé. Commande de vente {existing.name}.")
        return

    central = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
    if not central:
        raise RuntimeError("Il faut un entrepôt pour la société de test.")
    store = env["stock.warehouse"].create({
        "name": "Magasin Bruxelles - Démo",
        "code": "BDEMO",
        "company_id": company.id,
    })
    supplier = env["res.partner"].create({
        "name": "Fournisseur BikeShopping - Démo",
        "supplier_rank": 1,
    })
    customer = env["res.partner"].create({
        "name": "Client BikeShopping - Démo",
        "customer_rank": 1,
    })
    frame = env["product.product"].create({
        "name": "Cadre urbain - Démo",
        "default_code": "BS-DEMO-CADRE",
        "is_storable": True,
        "purchase_ok": True,
        "sale_ok": False,
    })
    wheel = env["product.product"].create({
        "name": "Roue urbaine - Démo",
        "default_code": "BS-DEMO-ROUE",
        "is_storable": True,
        "purchase_ok": True,
        "sale_ok": False,
    })
    bike = env["product.product"].create({
        "name": "Vélo urbain - Démo",
        "default_code": "BS-DEMO-VELO",
        "is_storable": True,
        "tracking": "serial",
        "purchase_ok": False,
        "invoice_policy": "delivery",
        "list_price": 520,
    })

    purchase = env["purchase.order"].create({
        "partner_id": supplier.id,
        "picking_type_id": central.in_type_id.id,
        "order_line": [
            Command.create({"product_id": frame.id, "product_qty": 2, "price_unit": 100}),
            Command.create({"product_id": wheel.id, "product_qty": 4, "price_unit": 40}),
        ],
    })
    purchase.button_confirm()
    receipt = purchase.picking_ids
    validate_picking(receipt)

    bom = env["mrp.bom"].create({
        "product_tmpl_id": bike.product_tmpl_id.id,
        "product_qty": 1,
        "bom_line_ids": [
            Command.create({"product_id": frame.id, "product_qty": 1}),
            Command.create({"product_id": wheel.id, "product_qty": 2}),
        ],
    })
    sale_lot, sale_mo, sale_transfer = manufacture_and_transfer(
        env, bike, bom, central, store, "BS-DEMO-VENTE-001", "sale"
    )
    sale = env["sale.order"].create({
        "partner_id": customer.id,
        "warehouse_id": store.id,
        "client_order_ref": DEMO_REFERENCE,
        "order_line": [Command.create({"product_id": bike.id, "product_uom_qty": 1})],
    })
    sale.action_confirm()
    delivery = sale.picking_ids
    delivery.action_assign()
    if delivery.move_line_ids.lot_id != sale_lot:
        raise RuntimeError(f"Numéro incorrect sur la livraison {delivery.name}")
    validate_picking(delivery)
    invoice = sale._create_invoices()
    invoice.action_post()
    if invoice.state != "posted" or not invoice.line_ids:
        raise RuntimeError("La facture de démonstration doit être comptabilisée.")

    rental_lot, rental_mo, rental_transfer = manufacture_and_transfer(
        env, bike, bom, central, store, "BS-DEMO-LOC-001", "rental"
    )
    internal_group = env.ref("base.group_user")
    users = env["res.users"].with_context(no_reset_password=True)
    seller = users.create({
        "name": "Vendeur BikeShopping - Démo",
        "login": "bikeshopping-demo-vente",
        "groups_id": [Command.set((internal_group | env.ref(
            "bike_retail_base.group_bike_salesperson"
        )).ids)],
    })
    mechanic = users.create({
        "name": "Mécanicien BikeShopping - Démo",
        "login": "bikeshopping-demo-atelier",
        "groups_id": [Command.set((internal_group | env.ref(
            "bike_retail_base.group_bike_mechanic"
        )).ids)],
    })
    now = fields.Datetime.now()
    booking = {
        "customer_id": customer.id,
        "bike_lot_id": rental_lot.id,
        "pickup_warehouse_id": store.id,
        "start_date": now - timedelta(days=2),
        "end_date": now - timedelta(days=1),
    }
    rentals = env["bike.rental"].with_user(seller)
    rental = rentals.create(booking.copy())
    rental.action_confirm()
    inspections = env["bike.rental.inspection"].with_user(mechanic)
    inspections.create({
        "rental_id": rental.id,
        "inspection_type": "departure",
        "result": "passed",
        "notes": "Vérification fictive au départ.",
    })
    rental.action_start_rental()
    rental.action_register_return()
    inspections.create({
        "rental_id": rental.id,
        "inspection_type": "return",
        "result": "passed",
        "notes": "Vérification fictive au retour.",
    })
    rental.with_user(mechanic).action_validate_inspection()
    draft = rentals.create({
        **booking,
        "start_date": now + timedelta(days=1),
        "end_date": now + timedelta(days=2),
    })
    print(f"Achat {purchase.name} et réception {receipt.name}")
    print(f"Fabrications {sale_mo.name}, {rental_mo.name}")
    print(f"Transferts {sale_transfer.name}, {rental_transfer.name}")
    print(f"Vente {sale.name}, livraison {delivery.name}, facture {invoice.name}")
    print(f"Location {rental.id} terminée et demande {draft.id} en brouillon")


load_demo(env)
env.cr.commit()

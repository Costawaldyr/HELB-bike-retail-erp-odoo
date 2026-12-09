"""Charge un catalogue fictif dans une base de test via le shell Odoo.

Les identifiants externes propres au script permettent de le relancer sans
modifier les produits ou les quantités déjà créés lors du premier passage.
"""

from odoo import fields


NAMESPACE = "bikeshopping_catalog_demo"

# Référence, nom, catégorie, prix de vente, coût, prix de location journalier.
BIKES = [
    ("CITY-01", "Vélo urbain City 7", "urbain", 549, 320, 18),
    ("CITY-02", "Vélo urbain City confort", "urbain", 699, 410, 22),
    ("CITY-03", "Vélo pliant Compact", "urbain", 629, 365, 20),
    ("CITY-04", "Vélo cargo Family", "urbain", 2290, 1500, 55),
    ("VTT-01", "VTT Trail 27,5", "vtt", 749, 450, 25),
    ("VTT-02", "VTT Trail 29", "vtt", 949, 580, 30),
    ("VTT-03", "VTT junior Explorer", "vtt", 429, 245, 16),
    ("VTT-04", "VTT tout suspendu Adventure", "vtt", 1790, 1120, 45),
    ("ROAD-01", "Vélo de route Sprint", "route", 1190, 740, 35),
    ("ROAD-02", "Vélo gravel Discovery", "route", 1390, 870, 38),
    ("ROAD-03", "Vélo de route Endurance", "route", 1690, 1060, 42),
    ("ROAD-04", "Vélo trekking Voyage", "route", 899, 540, 28),
    ("ELEC-01", "Vélo électrique City E", "electrique", 2190, 1450, 48),
    ("ELEC-02", "Vélo électrique Trek E", "electrique", 2790, 1850, 58),
    ("ELEC-03", "VTT électrique Trail E", "electrique", 3290, 2200, 70),
    ("ELEC-04", "Vélo pliant électrique Compact E", "electrique", 1890, 1220, 45),
]

# Référence, nom, catégorie, prix de vente, coût, quantité centrale, quantité magasin.
SUPPLIES = [
    ("ACC-01", "Casque urbain noir", "accessoire", 49, 25, 12, 8),
    ("ACC-02", "Casque VTT réglable", "accessoire", 69, 36, 10, 6),
    ("ACC-03", "Antivol en U", "accessoire", 45, 22, 12, 8),
    ("ACC-04", "Antivol chaîne", "accessoire", 39, 19, 10, 6),
    ("ACC-05", "Éclairage LED avant et arrière", "accessoire", 32, 15, 15, 10),
    ("ACC-06", "Sonnette de vélo", "accessoire", 9, 4, 20, 10),
    ("ACC-07", "Porte-bagages arrière", "accessoire", 39, 20, 8, 4),
    ("ACC-08", "Sacoche de vélo étanche", "accessoire", 59, 30, 8, 4),
    ("ACC-09", "Panier avant", "accessoire", 29, 14, 8, 4),
    ("ACC-10", "Pompe à vélo portable", "accessoire", 25, 12, 12, 6),
    ("ACC-11", "Porte-bidon", "accessoire", 12, 5, 15, 8),
    ("ACC-12", "Gourde de vélo", "accessoire", 14, 6, 15, 8),
    ("PART-01", "Chambre à air 700", "piece", 9, 4, 30, 12),
    ("PART-02", "Chambre à air 27,5", "piece", 10, 4.5, 25, 10),
    ("PART-03", "Pneu urbain 700", "piece", 29, 14, 16, 8),
    ("PART-04", "Pneu VTT 29", "piece", 39, 20, 12, 6),
    ("PART-05", "Chaîne 9 vitesses", "piece", 24, 11, 16, 6),
    ("PART-06", "Plaquettes de frein", "piece", 18, 8, 20, 8),
    ("PART-07", "Câble de frein", "piece", 7, 3, 25, 10),
    ("PART-08", "Selle confort", "piece", 35, 17, 10, 5),
    ("PART-09", "Pédales plates", "piece", 22, 10, 10, 5),
    ("PART-10", "Poignées ergonomiques", "piece", 19, 9, 10, 5),
    ("PART-11", "Cadre vélo urbain", "piece", 199, 110, 6, 0),
    ("PART-12", "Roue vélo urbain", "piece", 89, 46, 12, 0),
]

CATEGORIES = {
    "urbain": "Vélos urbains - Démo",
    "vtt": "VTT - Démo",
    "route": "Vélos route et trekking - Démo",
    "electrique": "Vélos électriques - Démo",
    "accessoire": "Accessoires - Démo",
    "piece": "Pièces détachées - Démo",
}


def owned_record(env, model, key, values, collision_domain=None):
    """Crée une fois sans jamais adopter ni écraser un enregistrement existant."""
    external_id = f"{NAMESPACE}.{key}"
    record = env.ref(external_id, raise_if_not_found=False)
    if record:
        if record._name != model:
            raise RuntimeError(f"Identifiant {external_id} associé à un mauvais modèle.")
        return record, False
    if collision_domain and env[model].search_count(collision_domain):
        raise RuntimeError(f"Collision pour {external_id} : vérifiez la base avant import.")
    record = env[model].create(values)
    env["ir.model.data"].create({
        "module": NAMESPACE,
        "name": key,
        "model": model,
        "res_id": record.id,
        "noupdate": True,
    })
    return record, True


def add_stock(env, product, location, quantity, lot=None):
    """Applique un inventaire initial uniquement aux nouveaux articles du script."""
    if not quantity:
        return
    quant = env["stock.quant"].with_context(inventory_mode=True).create({
        "product_id": product.id,
        "location_id": location.id,
        "lot_id": lot.id if lot else False,
        "inventory_quantity": quantity,
    })
    quant.action_apply_inventory()


def load_catalog(env):
    company = env.company
    store = env["stock.warehouse"].search([
        ("company_id", "=", company.id), ("code", "=", "BDEMO"),
    ], limit=1)
    central = env["stock.warehouse"].search([
        ("company_id", "=", company.id), ("code", "!=", "BDEMO"),
    ], order="id", limit=1)
    if not store or not central:
        raise RuntimeError("Centrale ou magasin BDEMO manquant : charger d'abord le scénario de démo.")

    categories = {}
    for key, name in CATEGORIES.items():
        categories[key], _ = owned_record(env, "product.category", f"category_{key}", {"name": name})

    created_products = 0
    created_lots = 0
    for code, name, category, price, cost, daily_rate in BIKES:
        reference = f"BS-MOCK-{code}"
        product, created = owned_record(env, "product.product", f"product_{code.replace('-', '_')}", {
            "name": f"{name} - Démo", "default_code": reference,
            "categ_id": categories[category].id, "is_storable": True,
            "tracking": "serial", "list_price": price, "standard_price": cost,
            "sale_ok": True, "purchase_ok": True,
        }, [("default_code", "=", reference)])
        created_products += int(created)
        # Un exemplaire vendable et un exemplaire pour la location par modèle.
        for usage, suffix in (("sale", "VENTE"), ("rental", "LOC")):
            serial = f"{reference}-{suffix}-001"
            lot, new_lot = owned_record(env, "stock.lot", f"lot_{code.replace('-', '_')}_{usage}", {
                "name": serial, "product_id": product.id, "company_id": company.id,
                "bike_usage": usage, "daily_rental_price": daily_rate if usage == "rental" else 0,
                "weekly_rental_price": daily_rate * 5 if usage == "rental" else 0,
                "monthly_rental_price": daily_rate * 15 if usage == "rental" else 0,
            }, [("name", "=", serial), ("company_id", "=", company.id)])
            if new_lot:
                add_stock(env, product, store.lot_stock_id, 1, lot)
                created_lots += 1

    for code, name, category, price, cost, central_qty, store_qty in SUPPLIES:
        reference = f"BS-MOCK-{code}"
        product, created = owned_record(env, "product.product", f"product_{code.replace('-', '_')}", {
            "name": f"{name} - Démo", "default_code": reference,
            "categ_id": categories[category].id, "is_storable": True,
            "list_price": price, "standard_price": cost,
            "sale_ok": True, "purchase_ok": True,
        }, [("default_code", "=", reference)])
        if created:
            add_stock(env, product, central.lot_stock_id, central_qty)
            add_stock(env, product, store.lot_stock_id, store_qty)
            created_products += 1

    print(f"Catalogue fictif : {created_products} produits et {created_lots} vélos numérotés créés.")
    print(f"Emplacements : {central.display_name} et {store.display_name}. Date : {fields.Date.today()}.")
    print("Une relance conserve les articles et stocks existants sans les réinitialiser.")


load_catalog(env)
env.cr.commit()

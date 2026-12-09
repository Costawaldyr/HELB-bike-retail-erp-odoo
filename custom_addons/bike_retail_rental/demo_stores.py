"""Identification commune des magasins fictifs entre les scripts de démo."""

from odoo import Command


STORE_NAMESPACE = "bikeshopping_stores_demo"
STORE_CITIES = (
    "Bruxelles", "Anvers", "Gand", "Liège", "Namur", "Mons",
    "Charleroi", "Louvain", "Bruges", "Hasselt",
)


def find_central_warehouse(env, company, first_store):
    codes = ["BDEMO"] + [f"BD{i:02d}" for i in range(2, 11)] + [
        f"BDS{i:02d}" for i in range(2, 11)
    ]
    candidates = env["stock.warehouse"].search([
        ("company_id", "=", company.id), ("id", "!=", first_store.id),
        ("code", "not in", codes),
    ])
    if len(candidates) != 1:
        raise RuntimeError("Identifier un unique entrepôt central dans la base de démonstration.")
    return candidates


def ensure_demo_stores(env, company, first_store, central, namespace=STORE_NAMESPACE):
    """Crée ou retrouve les neuf autres magasins sans adopter de données inconnues."""
    if first_store.company_id != company or first_store.code != "BDEMO":
        raise RuntimeError("Le magasin de Bruxelles attendu doit utiliser le code BDEMO.")
    warehouses = env["stock.warehouse"].with_company(company)
    stores = first_store
    created_count = 0
    for number, city in enumerate(STORE_CITIES[1:], start=2):
        key = f"store_{number:02d}"
        external_id = f"{namespace}.{key}"
        mapped = env.ref(external_id, raise_if_not_found=False)
        if mapped and (mapped._name != "stock.warehouse" or mapped.company_id != company):
            raise RuntimeError(f"Identifiant {external_id} incompatible avec cette société.")
        candidates = warehouses.search([
            ("company_id", "=", company.id),
            ("code", "in", [f"BD{number:02d}", f"BDS{number:02d}"]),
        ])
        if len(candidates) > 1 or (mapped and candidates != mapped):
            raise RuntimeError(f"Deux magasins de démo revendiquent la position {number:02d}.")
        if mapped:
            store = mapped
        elif candidates:
            store = candidates
            names = (f"Magasin {city} - Démo", f"Magasin {number:02d} - Démo")
            if store.name not in names:
                raise RuntimeError(f"Le code {store.code} appartient à un magasin non reconnu.")
        else:
            store = warehouses.create({
                "name": f"Magasin {city} - Démo", "code": f"BD{number:02d}",
                "company_id": company.id,
            })
            created_count += 1
        if not mapped:
            env["ir.model.data"].create({
                "module": namespace, "name": key, "model": "stock.warehouse",
                "res_id": store.id, "noupdate": True,
            })
        stores |= store
    for store in stores:
        if central not in store.resupply_wh_ids:
            store.write({"resupply_wh_ids": [Command.link(central.id)]})
    return stores, created_count

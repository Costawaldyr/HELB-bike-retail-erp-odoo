"""Crée dix magasins et caisses fictifs dans la base de test BikeShopping."""

from odoo.addons.bike_retail_rental.demo_stores import (
    STORE_CITIES, ensure_demo_stores, find_central_warehouse,
)

NAMESPACE = "bikeshopping_stores_demo"


def owned(env, model, key, values, domain=None):
    name = f"{NAMESPACE}.{key}"
    record = env.ref(name, raise_if_not_found=False)
    if record:
        if record._name != model:
            raise RuntimeError(f"Identifiant {name} associé au mauvais modèle.")
        return record, False
    if domain and env[model].search_count(domain):
        raise RuntimeError(f"Collision pour {name} : vérifiez la base avant import.")
    record = env[model].create(values)
    env["ir.model.data"].create({
        "module": NAMESPACE, "name": key, "model": model,
        "res_id": record.id, "noupdate": True,
    })
    return record, True


def load_stores(env):
    company = env.company
    first_store = env["stock.warehouse"].search([
        ("company_id", "=", company.id), ("code", "=", "BDEMO"),
        ("name", "=", "Magasin Bruxelles - Démo"),
    ], limit=1)
    if not first_store:
        raise RuntimeError("Magasin BDEMO manquant : charger d'abord le scénario de démonstration.")
    central = find_central_warehouse(env, company, first_store)
    stores, new_stores = ensure_demo_stores(env, company, first_store, central)

    new_pos = 0
    for index, city in enumerate(STORE_CITIES, start=1):
        store = first_store if index == 1 else env.ref(f"{NAMESPACE}.store_{index:02}")
        journal_code = f"BC{index:02}"
        journal, _ = owned(env, "account.journal", f"journal_{index:02}", {
            "name": f"Caisse {city} - Démo", "code": journal_code,
            "type": "cash", "company_id": company.id,
        }, [("code", "=", journal_code), ("company_id", "=", company.id)])
        payment, _ = owned(env, "pos.payment.method", f"payment_{index:02}", {
            "name": f"Espèces {city} - Démo", "journal_id": journal.id,
            "company_id": company.id,
        })
        pos, created = owned(env, "pos.config", f"pos_{index:02}", {
            "name": f"Caisse {city} - Démo", "company_id": company.id,
            "picking_type_id": store.out_type_id.id,
            "payment_method_ids": [(6, 0, payment.ids)],
        })
        if pos.picking_type_id != store.out_type_id:
            raise RuntimeError(f"La caisse {pos.display_name} ne correspond plus au magasin {city}.")
        new_pos += int(created)

    print(f"Réseau fictif : {new_stores} magasins et {new_pos} caisses créés.")
    print(f"Centrale de réapprovisionnement : {central.display_name}.")
    print("Les stocks existants ne sont pas modifiés par ce script.")


load_stores(env)
env.cr.commit()

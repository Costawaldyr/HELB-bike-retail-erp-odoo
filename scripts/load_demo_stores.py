"""Crée dix magasins et caisses fictifs dans la base de test BikeShopping."""

NAMESPACE = "bikeshopping_stores_demo"
STORES = [
    ("BDEMO", "Bruxelles"),
    ("BD02", "Anvers"),
    ("BD03", "Gand"),
    ("BD04", "Liège"),
    ("BD05", "Namur"),
    ("BD06", "Mons"),
    ("BD07", "Charleroi"),
    ("BD08", "Louvain"),
    ("BD09", "Bruges"),
    ("BD10", "Hasselt"),
]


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
    central = env["stock.warehouse"].search([
        ("company_id", "=", company.id), ("code", "not in", [item[0] for item in STORES]),
    ], order="id", limit=1)
    if not central:
        raise RuntimeError("Entrepôt central manquant : charger d'abord le scénario de démonstration.")

    new_stores = 0
    new_pos = 0
    for index, (code, city) in enumerate(STORES, start=1):
        if code == "BDEMO":
            store = first_store
        else:
            store, created = owned(env, "stock.warehouse", f"store_{index:02}", {
                "name": f"Magasin {city} - Démo", "code": code, "company_id": company.id,
            }, [("code", "=", code), ("company_id", "=", company.id)])
            new_stores += int(created)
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
        if central not in store.resupply_wh_ids:
            store.write({"resupply_wh_ids": [(4, central.id)]})
        new_pos += int(created)

    print(f"Réseau fictif : {new_stores} magasins et {new_pos} caisses créés.")
    print(f"Centrale de réapprovisionnement : {central.display_name}.")
    print("Les neuf nouveaux magasins ne reçoivent pas de stock automatiquement.")


load_stores(env)
env.cr.commit()

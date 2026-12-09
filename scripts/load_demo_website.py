"""Configure une boutique fictive locale avec accessoires et modes de livraison."""

NAMESPACE = "bikeshopping_website_demo"


def owned(env, model, key, values):
    identifier = f"{NAMESPACE}.{key}"
    record = env.ref(identifier, raise_if_not_found=False)
    if record:
        if record._name != model:
            raise RuntimeError(f"Identifiant {identifier} associé au mauvais modèle.")
        return record, False
    record = env[model].create(values)
    env["ir.model.data"].create({
        "module": NAMESPACE, "name": key, "model": model,
        "res_id": record.id, "noupdate": True,
    })
    return record, True


def load_website_demo(env):
    required = ("website_sale", "website_sale_stock", "website_sale_collect", "delivery", "bike_retail_website")
    installed = set(env["ir.module.module"].search([
        ("name", "in", required), ("state", "=", "installed"),
    ]).mapped("name"))
    if set(required) != installed:
        raise RuntimeError("Installer Boutique, stock web, retrait en magasin, livraison et bike_retail_website.")
    website = env["website"].search([("company_id", "=", env.company.id)], limit=1)
    store = env["stock.warehouse"].search([
        ("company_id", "=", env.company.id), ("code", "=", "BDEMO"),
    ], limit=1)
    if not website or not store:
        raise RuntimeError("Site ou magasin BDEMO manquant.")
    if env.ref(f"{NAMESPACE}.configured_website", raise_if_not_found=False):
        print("Boutique fictive déjà configurée ; aucune donnée existante modifiée.")
        return

    # Only non-serialised products are published until website availability can
    # distinguish a sale bicycle from a rental bicycle of the same model.
    codes = [f"ACC_{i:02}" for i in range(1, 13)] + [f"PART_{i:02}" for i in range(1, 11)]
    products = env["product.product"]
    for code in codes:
        product = env.ref(f"bikeshopping_catalog_demo.product_{code}", raise_if_not_found=False)
        if not product:
            raise RuntimeError(f"Produit fictif {code} manquant : charger le catalogue d'abord.")
        products |= product
    website.write({"warehouse_id": store.id})
    products.product_tmpl_id.write({"is_published": True, "allow_out_of_stock_order": False})

    shipping_product, _ = owned(env, "product.product", "shipping_product", {
        "name": "Livraison à domicile - Démo", "type": "service",
        "sale_ok": False, "purchase_ok": False,
    })
    pickup_product, _ = owned(env, "product.product", "pickup_product", {
        "name": "Retrait magasin - Démo", "type": "service",
        "sale_ok": False, "purchase_ok": False,
    })
    shipping, _ = owned(env, "delivery.carrier", "shipping", {
        "name": "Livraison à domicile - Démo", "product_id": shipping_product.id,
        "delivery_type": "fixed", "fixed_price": 8, "website_id": website.id,
        "is_published": True,
    })
    pickup, _ = owned(env, "delivery.carrier", "pickup", {
        "name": "Retrait magasin - Démo", "product_id": pickup_product.id,
        "delivery_type": "in_store", "fixed_price": 0, "website_id": website.id,
        "warehouse_ids": [(6, 0, store.ids)], "is_published": True,
    })
    env["ir.model.data"].create({
        "module": NAMESPACE, "name": "configured_website", "model": "website",
        "res_id": website.id, "noupdate": True,
    })
    print(f"Boutique fictive : {len(products)} accessoires et pièces publiés sur {website.name}.")
    print(f"Stock : {store.name} ; livraison fictive : {shipping.fixed_price} ; retrait : {pickup.fixed_price}.")
    bike = env.ref("bikeshopping_catalog_demo.product_CITY_01", raise_if_not_found=False)
    if bike:
        print(f"Stock web vendable du vélo {bike.name} : {website._get_product_available_qty(bike)}.")
    print("Les vélos restent non publiés tant que la réservation de stock ne sélectionne pas exclusivement les numéros vendables.")


load_website_demo(env)
env.cr.commit()

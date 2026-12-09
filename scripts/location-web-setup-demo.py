"""Active le magasin et le compte de service fictifs pour la location web de test."""

website = env["website"].search([("company_id", "=", env.company.id)], limit=1)
store = env["stock.warehouse"].search([
    ("company_id", "=", env.company.id), ("code", "=", "BDEMO"),
], limit=1)
seller = env["res.users"].search([("login", "=", "bikeshopping-demo-vente")], limit=1)
if not website or not store or not seller:
    raise RuntimeError("Charger d'abord le scénario de démonstration BikeShopping.")
configured = website.company_id.sudo().bike_rental_web_service_user_id
if configured and configured != seller:
    raise RuntimeError("Un autre compte de service est déjà configuré ; vérifiez-le sans l'écraser.")
if not seller.active or seller.share or not seller.has_group("bike_retail_base.group_bike_salesperson"):
    raise RuntimeError("Le compte vendeur fictif doit être actif et avoir le rôle vendeur Bike Retail.")
if website.company_id not in seller.company_ids:
    raise RuntimeError("Le compte fictif ne peut pas accéder à la société du site.")
website.company_id.sudo().bike_rental_web_service_user_id = seller
store.bike_rental_online = True
print(f"Location web de test activée pour {store.name} avec le compte vendeur fictif.")
env.cr.commit()

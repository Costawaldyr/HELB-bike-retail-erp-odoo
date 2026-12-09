"""Ajoute des tarifs fictifs aux vélos du catalogue de démonstration existant."""

data = env["ir.model.data"].search([
    ("module", "=", "bikeshopping_catalog_demo"),
    ("model", "=", "stock.lot"),
])
bikes = env["stock.lot"].browse(data.mapped("res_id")).exists().filtered(
    lambda bike: bike.bike_usage == "rental" and bike.daily_rental_price > 0
    and not bike.weekly_rental_price and not bike.monthly_rental_price
)
for bike in bikes:
    bike.write({
        "weekly_rental_price": bike.daily_rental_price * 5,
        "monthly_rental_price": bike.daily_rental_price * 15,
    })
print(f"Tarifs fictifs ajoutés à {len(bikes)} vélos de démonstration.")
env.cr.commit()

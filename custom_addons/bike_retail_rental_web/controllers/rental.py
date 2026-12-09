from datetime import datetime

import pytz
from odoo import http, fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request


class RentalWebsite(http.Controller):
    def _timezone(self):
        name = request.env.user.tz or request.website.company_id.partner_id.tz or "UTC"
        try:
            return pytz.timezone(name)
        except pytz.UnknownTimeZoneError:
            return pytz.UTC

    def _parse_local_datetime(self, value):
        local = datetime.strptime(value or "", "%Y-%m-%dT%H:%M")
        return self._timezone().localize(local, is_dst=None).astimezone(pytz.UTC).replace(tzinfo=None)

    def _search_values(self, params, error=None):
        stores = request.env["stock.warehouse"].sudo().search([
            ("company_id", "=", request.website.company_id.id),
            ("bike_rental_online", "=", True), ("active", "=", True),
        ], order="name, id")
        values = {
            "stores": [{"id": store.id, "name": store.name} for store in stores],
            "selected_store": str(params.get("store_id", "")),
            "start_value": params.get("start", ""), "end_value": params.get("end", ""),
            "timezone_name": self._timezone().zone,
            "bicycles": [], "searched": False, "error": error,
        }
        if error or not all(params.get(key) for key in ("store_id", "start", "end")):
            return values
        try:
            start = self._parse_local_datetime(params.get("start"))
            end = self._parse_local_datetime(params.get("end"))
            rentals = request.env["bike.rental"]
            store, start, end = rentals._website_validate_request(
                request.website, params.get("store_id"), start, end,
            )
            values["bicycles"] = rentals._website_available_bicycles(request.website, store, start, end)
            values["searched"] = True
        except (ValueError, TypeError, OverflowError, pytz.InvalidTimeError, ValidationError, AccessError):
            values["error"] = "Vérifiez le magasin et les dates. Choisissez des heures valides dans le fuseau indiqué."
        return values

    @http.route("/location/velos", type="http", auth="user", website=True, methods=["GET"])
    def search_bicycles(self, **params):
        return request.render("bike_retail_rental_web.rental_search", self._search_values(params))

    @http.route("/location/velos/reserver", type="http", auth="user", website=True, methods=["POST"], csrf=True)
    def reserve_bicycle(self, **params):
        try:
            start = self._parse_local_datetime(params.get("start"))
            end = self._parse_local_datetime(params.get("end"))
            with request.env.cr.savepoint():
                rental_id = request.env["bike.rental"]._website_create_reservation(
                    request.website, params.get("store_id"), params.get("bicycle_id"), start, end,
                )
        except (ValueError, TypeError, OverflowError, pytz.InvalidTimeError, ValidationError, AccessError, UserError):
            values = self._search_values(params, error=(
                "Cette réservation ne peut pas être confirmée. Vérifiez les dates et la disponibilité du vélo."
            ))
            return request.render("bike_retail_rental_web.rental_search", values)
        return request.redirect(f"/my/bike-rentals/{rental_id}", code=303)

    def _own_rentals(self):
        return request.env["bike.rental"].sudo().search([
            ("customer_id", "=", request.env.user.partner_id.id),
            ("website_request_user_id", "=", request.env.user.id),
            ("company_id", "=", request.website.company_id.id),
        ], order="start_date desc, id desc", limit=50)

    def _display_values(self, rental):
        def local_time(value):
            return (fields.Datetime.to_datetime(value).replace(tzinfo=pytz.UTC)
                    .astimezone(self._timezone()).strftime("%d/%m/%Y %H:%M %Z")) if value else ""
        return {
            "id": rental.id, "reference": rental.reference, "product": rental.bike_lot_id.product_id.display_name,
            "serial": rental.bike_lot_id.name, "store": rental.pickup_warehouse_id.name,
            "start": local_time(rental.start_date), "end": local_time(rental.end_date),
            "state": dict(rental._fields["state"]._description_selection(request.env)).get(rental.state, rental.state),
            "total": rental.total_price, "currency": rental.currency_id.symbol,
        }

    @http.route("/my/bike-rentals", type="http", auth="user", website=True, methods=["GET"])
    def my_rentals(self, **kwargs):
        return request.render("bike_retail_rental_web.rental_list", {
            "rentals": [self._display_values(rental) for rental in self._own_rentals()],
        })

    @http.route("/my/bike-rentals/<int:rental_id>", type="http", auth="user", website=True, methods=["GET"])
    def my_rental(self, rental_id, **kwargs):
        rental = request.env["bike.rental"].sudo().search([
            ("id", "=", rental_id), ("customer_id", "=", request.env.user.partner_id.id),
            ("website_request_user_id", "=", request.env.user.id),
            ("company_id", "=", request.website.company_id.id),
        ], limit=1)
        if not rental:
            return request.not_found()
        return request.render("bike_retail_rental_web.rental_detail", {"rental": self._display_values(rental)})

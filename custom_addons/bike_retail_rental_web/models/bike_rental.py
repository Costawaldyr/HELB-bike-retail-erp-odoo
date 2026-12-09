from datetime import timedelta

from odoo import _, api, fields, models, SUPERUSER_ID
from odoo.exceptions import AccessError, ValidationError


class BikeRental(models.Model):
    _inherit = "bike.rental"

    website_request_user_id = fields.Many2one(
        "res.users", string="Online requester", readonly=True, copy=False,
        ondelete="restrict", groups="base.group_user",
    )

    @api.model
    def _website_service_user(self, website):
        service_user = website.company_id.sudo().bike_rental_web_service_user_id
        if (not service_user or not service_user.active or service_user.share
                or website.company_id not in service_user.company_ids
                or not service_user.has_group("bike_retail_base.group_bike_salesperson")):
            raise ValidationError(_("Online rental is temporarily unavailable."))
        return service_user

    @api.model
    def _website_validate_request(self, website, store_id, start, end):
        """Validate the public inputs before using elevated inventory access."""
        if self.env.user._is_public():
            raise AccessError(_("Sign in before booking a bicycle."))
        try:
            store_id = int(store_id)
            start = fields.Datetime.to_datetime(start)
            end = fields.Datetime.to_datetime(end)
        except (TypeError, ValueError, OverflowError):
            raise ValidationError(_("Choose a valid store and rental period."))
        store = self.env["stock.warehouse"].sudo().search([
            ("id", "=", store_id), ("company_id", "=", website.company_id.id),
            ("bike_rental_online", "=", True), ("active", "=", True),
        ], limit=1)
        if not store or not start or not end or start >= end:
            raise ValidationError(_("Choose a valid store and rental period."))
        if start < fields.Datetime.now():
            raise ValidationError(_("The rental must begin in the future."))
        if end - start > timedelta(days=366):
            raise ValidationError(_("Online rentals are limited to 366 days."))
        self._website_service_user(website)
        return store, start, end

    @api.model
    def _website_available_bicycles(self, website, store, start, end):
        """Use the same server-side validation as a confirmed counter booking."""
        quants = self.env["stock.quant"].sudo().search([
            ("company_id", "=", website.company_id.id),
            ("location_id", "child_of", store.lot_stock_id.id),
            ("location_id.usage", "=", "internal"),
            ("lot_id.bike_usage", "=", "rental"),
            ("lot_id.product_id.tracking", "=", "serial"),
            ("quantity", ">", 0),
        ])
        lots = quants.filtered(lambda quant: quant.available_quantity > 0).mapped("lot_id")
        result = []
        for bicycle in lots.sorted(key=lambda lot: (lot.product_id.name or "", lot.name or "", lot.id)):
            if bicycle.daily_rental_price <= 0:
                continue
            preview = self.with_user(SUPERUSER_ID).new({
                "customer_id": self.env.user.partner_id.id, "bike_lot_id": bicycle.id,
                "pickup_warehouse_id": store.id, "start_date": start,
                "end_date": end, "state": "confirmed",
            })
            try:
                preview._check_dates()
                preview._check_bicycle_for_rental()
                preview._check_pickup_stock()
                preview._check_bicycle_availability()
            except ValidationError:
                continue
            result.append({
                "id": bicycle.id, "product": bicycle.product_id.display_name,
                "serial": bicycle.name, "total": preview.total_price,
                "currency": store.company_id.currency_id.symbol,
            })
        return result

    @api.model
    def _website_create_reservation(self, website, store_id, bicycle_id, start, end):
        """Confirm as a controlled service user; never accept a customer from the form."""
        store, start, end = self._website_validate_request(website, store_id, start, end)
        try:
            bicycle_id = int(bicycle_id)
        except (TypeError, ValueError, OverflowError):
            raise ValidationError(_("Select an available bicycle."))
        bicycle = self.env["stock.lot"].sudo().search([
            ("id", "=", bicycle_id), ("bike_usage", "=", "rental"),
            ("product_id.tracking", "=", "serial"),
            ("daily_rental_price", ">", 0),
            ("company_id", "in", [False, website.company_id.id]),
        ], limit=1)
        if not bicycle:
            raise ValidationError(_("Select an available bicycle."))
        service_user = self._website_service_user(website)
        rental = self.with_user(service_user).with_company(website.company_id).create({
            "customer_id": self.env.user.partner_id.id,
            "bike_lot_id": bicycle.id, "pickup_warehouse_id": store.id,
            "start_date": start, "end_date": end,
            "website_request_user_id": self.env.user.id,
        })
        # This invokes the same row lock, validation and price freeze as the counter.
        rental.action_confirm()
        return rental.id

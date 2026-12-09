from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def write(self, values):
        result = super().write(values)
        if "partner_id" in values:
            self.filtered(lambda order: order.state in ("draft", "sent")).order_line._apply_bike_vip_discount()
        return result

    def action_confirm(self):
        self.filtered(lambda order: order.state in ("draft", "sent")).order_line._apply_bike_vip_discount()
        return super().action_confirm()


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    bike_vip_applied = fields.Boolean(copy=False, readonly=True)
    bike_vip_base_discount = fields.Float(copy=False, readonly=True, digits="Discount")

    def _apply_bike_vip_discount(self):
        for line in self.filtered(lambda item: item.order_id.state in ("draft", "sent")):
            if line.display_type or not line.product_id:
                continue
            eligible = line.price_unit > 0 and not getattr(line, "is_delivery", False)
            if "is_reward_line" in line._fields and line.is_reward_line:
                eligible = False
            vip = eligible and line.order_id.partner_id.with_company(line.company_id).bike_is_vip
            base = line.bike_vip_base_discount if line.bike_vip_applied else line.discount
            effective = base + (100 - base) * 0.01 if vip else base
            super(SaleOrderLine, line.with_context(bike_vip_updating=True)).write({
                "discount": effective,
                "bike_vip_base_discount": base if vip else 0,
                "bike_vip_applied": vip,
            })

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._apply_bike_vip_discount()
        return lines

    def write(self, values):
        if self.env.context.get("bike_vip_updating"):
            return super().write(values)
        if "discount" in values:
            # A user-entered discount is the base to which the VIP benefit applies.
            result = super().write({**values, "bike_vip_applied": False, "bike_vip_base_discount": 0})
            self._apply_bike_vip_discount()
            return result
        result = super().write(values)
        return result

from odoo import _, api, models
from odoo.exceptions import ValidationError


class PosOrder(models.Model):
    _inherit = "pos.order"

    @api.model
    def check_bike_serials_before_payment(self, lines, company_id):
        company = self.env["res.company"].browse(company_id).exists()
        if company not in self.env.companies:
            raise ValidationError(_("The point of sale company is not accessible."))
        for line in lines:
            product = self.env["product.product"].browse(line["product_id"]).exists()
            if not product:
                raise ValidationError(_("The product no longer exists."))
            if product.tracking != "serial" or line["qty"] <= 0:
                continue
            serials = [serial.strip() for serial in line.get("serials", []) if serial.strip()]
            if len(serials) != line["qty"] or len(set(serials)) != len(serials):
                raise ValidationError(_("Enter one distinct serial number for each item before payment."))
            lots = self.env["stock.lot"].sudo().search([
                ("product_id", "=", product.id), ("name", "in", serials),
                ("company_id", "in", [False, company.id]),
            ])
            if len(lots) != len(serials) or any(lot.bike_usage == "rental" for lot in lots):
                raise ValidationError(_("A serial number is unknown or belongs to a rental bicycle. Check it before payment."))
        return True

    def _process_saved_order(self, draft):
        if not draft and self.state != "cancel":
            self.check_bike_serials_before_payment([{
                "product_id": line.product_id.id,
                "qty": line.qty,
                "serials": line.pack_lot_ids.mapped("lot_name"),
            } for line in self.lines], self.company_id.id)
        return super()._process_saved_order(draft)

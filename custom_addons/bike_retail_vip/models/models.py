from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    bike_vip_threshold = fields.Monetary(
        string="BikeShopping VIP threshold", currency_field="currency_id", default=3000,
        help="A customer becomes VIP when posted invoice totals exceed this amount.",
    )

    @api.constrains("bike_vip_threshold")
    def _check_bike_vip_threshold(self):
        for company in self:
            if company.bike_vip_threshold < 0:
                raise ValidationError(_("The VIP threshold cannot be negative."))

    def write(self, vals):
        result = super().write(vals)
        if "bike_vip_threshold" in vals:
            self.env["res.partner"].invalidate_model(["bike_vip_spend", "bike_is_vip"])
        return result


class ResPartner(models.Model):
    _inherit = "res.partner"

    bike_vip_currency_id = fields.Many2one("res.currency", compute="_compute_bike_vip", compute_sudo=True)
    bike_vip_spend = fields.Monetary(
        string="BikeShopping invoiced total", compute="_compute_bike_vip", compute_sudo=True,
        currency_field="bike_vip_currency_id", groups="account.group_account_user",
    )
    bike_is_vip = fields.Boolean(string="BikeShopping VIP", compute="_compute_bike_vip", compute_sudo=True)

    @api.depends_context("company")
    @api.depends("commercial_partner_id", "company_id")
    def _compute_bike_vip(self):
        commercial = self.mapped("commercial_partner_id")
        grouped = self.env["account.move"].sudo()._read_group(
            [
                ("company_id", "=", self.env.company.id),
                ("state", "=", "posted"),
                ("move_type", "in", ["out_invoice", "out_refund"]),
                ("commercial_partner_id", "in", commercial.ids),
            ],
            ["commercial_partner_id"], ["amount_total_signed:sum"],
        )
        totals = {partner.id: amount for partner, amount in grouped}
        for partner in self:
            amount = totals.get(partner.commercial_partner_id.id, 0.0)
            partner.bike_vip_currency_id = self.env.company.currency_id
            partner.bike_vip_spend = amount
            partner.bike_is_vip = self.env.company.currency_id.compare_amounts(
                amount, self.env.company.bike_vip_threshold,
            ) > 0


class AccountMove(models.Model):
    _inherit = "account.move"

    def write(self, vals):
        result = super().write(vals)
        if {"state", "partner_id", "amount_total_signed", "invoice_line_ids", "line_ids"}.intersection(vals):
            self.env["res.partner"].invalidate_model(["bike_vip_spend", "bike_is_vip"])
        return result

    def unlink(self):
        result = super().unlink()
        self.env["res.partner"].invalidate_model(["bike_vip_spend", "bike_is_vip"])
        return result

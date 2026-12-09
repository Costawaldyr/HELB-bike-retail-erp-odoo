from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools import SQL


class RentalDamageInvoiceWizard(models.TransientModel):
    _name = "bike.rental.damage.invoice.wizard"
    _description = "Prepare a draft invoice for recorded rental damage"

    rental_id = fields.Many2one("bike.rental", required=True, readonly=True)
    company_id = fields.Many2one("res.company", related="rental_id.company_id", readonly=True)
    currency_id = fields.Many2one("res.currency", related="rental_id.currency_id", readonly=True)
    inspection_id = fields.Many2one("bike.rental.inspection", required=True)
    product_id = fields.Many2one("product.product", required=True)
    amount = fields.Monetary(required=True, currency_field="currency_id")
    description = fields.Char(required=True)

    def action_prepare_invoice(self):
        self.ensure_one()
        self.rental_id.check_access("read")
        self.env["account.move"].check_access("create")
        rental = self.rental_id
        if rental.company_id not in self.env.companies:
            raise AccessError(_("The rental belongs to an unavailable company."))
        if rental.state not in ("to_inspect", "done"):
            raise UserError(_("Damage can only be invoiced after the bicycle is returned."))
        if (self.inspection_id.rental_id != rental or self.inspection_id.inspection_type != "return"
                or self.inspection_id.result != "failed"):
            raise ValidationError(_("Choose a failed return inspection for this rental."))
        if (self.product_id.type != "service" or not self.product_id.sale_ok
                or (self.product_id.company_id and self.product_id.company_id != rental.company_id)):
            raise ValidationError(_("Choose a saleable service product for this company."))
        if self.amount <= 0 or not (self.description or "").strip():
            raise ValidationError(_("Enter a positive amount and a description of the damage."))
        self.env.cr.execute(SQL("UPDATE bike_rental SET write_date = write_date WHERE id = %s", rental.id))
        if self.env["account.move"].sudo().search_count([
            ("bike_rental_damage_inspection_id", "=", self.inspection_id.id),
            ("move_type", "=", "out_invoice"), ("state", "!=", "cancel"),
        ]):
            raise UserError(_("An uncancelled damage invoice already exists for this inspection."))
        invoice = self.env["account.move"].with_company(rental.company_id).create({
            "move_type": "out_invoice", "company_id": rental.company_id.id,
            "partner_id": rental.customer_id.id, "bike_rental_id": rental.id,
            "bike_rental_damage_inspection_id": self.inspection_id.id,
            "invoice_origin": rental.reference,
            "invoice_line_ids": [(0, 0, {
                "product_id": self.product_id.id, "name": self.description.strip(),
                "quantity": 1, "price_unit": self.amount,
            })],
        })
        return {"type": "ir.actions.act_window", "res_model": "account.move",
                "res_id": invoice.id, "view_mode": "form", "target": "current"}

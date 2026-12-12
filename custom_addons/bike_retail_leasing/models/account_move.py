from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    # Lien vers le contrat qui a produit la facture (loyer ou rachat).
    leasing_contract_id = fields.Many2one(
        "bike.leasing.contract", string="Leasing Contract",
        index="btree_not_null", readonly=True, copy=False,
    )

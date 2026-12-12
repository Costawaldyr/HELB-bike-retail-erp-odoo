from odoo import models


class SaleOrder(models.Model):
    _name = "sale.order"
    _inherit = ["sale.order", "bike.satisfaction.mixin"]

    def action_confirm(self):
        result = super().action_confirm()
        # Une vente issue d'une réparation a déjà son enquête après entretien.
        self.filtered(lambda o: not o.repair_order_ids)._send_satisfaction_survey(
            "bike_retail_satisfaction.survey_after_sale"
        )
        return result

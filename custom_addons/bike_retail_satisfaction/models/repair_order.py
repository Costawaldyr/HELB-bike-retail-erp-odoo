from odoo import models


class RepairOrder(models.Model):
    _name = "repair.order"
    _inherit = ["repair.order", "bike.satisfaction.mixin"]

    def action_repair_done(self):
        result = super().action_repair_done()
        # Enquête après entretien : seulement quand la réparation est terminée.
        self.filtered(lambda r: r.state == "done")._send_satisfaction_survey(
            "bike_retail_satisfaction.survey_after_repair"
        )
        return result

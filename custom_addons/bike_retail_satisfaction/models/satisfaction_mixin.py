from markupsafe import Markup

from odoo import _, models


class SatisfactionSurveyMixin(models.AbstractModel):
    """Code commun : inviter le client d'un document à répondre à une enquête."""

    _name = "bike.satisfaction.mixin"
    _description = "Satisfaction survey invitation"

    def _send_satisfaction_survey(self, survey_xmlid):
        survey = self.env.ref(survey_xmlid, raise_if_not_found=False)
        if not survey:
            return
        for record in self.filtered("partner_id"):
            # Une invitation personnelle (lien unique) pour ce client.
            answer = survey.sudo()._create_answer(
                partner=record.partner_id, check_attempts=False,
            )
            url = answer.get_base_url() + answer.get_start_url()
            # Note interne dans l'historique du document, aucun e-mail envoyé.
            record.message_post(body=Markup(
                "%s <a href='%s' target='_blank'>%s</a>"
            ) % (_("Satisfaction survey created:"), url, survey.title))

from datetime import timedelta

from odoo import api, fields, models

# Période analysée, en jours, comptée à rebours depuis maintenant.
PERIOD_DAYS = 30

# Une location compte dès qu'elle est confirmée. Brouillons et annulations exclus.
COUNTED_STATES = ["confirmed", "in_progress", "to_inspect", "done"]


class StockLot(models.Model):
    _inherit = "stock.lot"

    rented_days_30d = fields.Float(
        string="Rented Days (30 days)",
        compute="_compute_fleet_occupancy",
        digits=(16, 1),
    )
    occupancy_rate_30d = fields.Float(
        string="Occupancy Rate (30 days)",
        compute="_compute_fleet_occupancy",
        help="Rented time divided by the 30-day period, in percent.",
    )

    @api.depends_context("uid")
    def _compute_fleet_occupancy(self):
        period_end = fields.Datetime.now()
        period_start = period_end - timedelta(days=PERIOD_DAYS)
        # Une seule recherche pour tous les vélos affichés.
        rentals = self.env["bike.rental"].search([
            ("bike_lot_id", "in", self.ids),
            ("state", "in", COUNTED_STATES),
            ("start_date", "<", period_end),
            ("end_date", ">", period_start),
        ])
        for lot in self:
            rented_seconds = 0.0
            for rental in rentals.filtered(lambda r: r.bike_lot_id == lot):
                # On ne garde que la partie de la location comprise dans la période.
                start = max(rental.start_date, period_start)
                end = min(rental.end_date, period_end)
                rented_seconds += (end - start).total_seconds()
            lot.rented_days_30d = rented_seconds / 86400
            lot.occupancy_rate_30d = lot.rented_days_30d / PERIOD_DAYS * 100

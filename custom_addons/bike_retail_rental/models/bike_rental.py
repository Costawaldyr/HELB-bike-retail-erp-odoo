from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


SALESPERSON_GROUP = "bike_retail_base.group_bike_salesperson"
MECHANIC_GROUP = "bike_retail_base.group_bike_mechanic"

BOOKING_FIELDS = {
    "customer_id",
    "bike_lot_id",
    "pickup_warehouse_id",
    "start_date",
    "end_date",
}

TRANSITIONS = {
    "confirmed": (("draft",), SALESPERSON_GROUP),
    "in_progress": (("confirmed",), SALESPERSON_GROUP),
    "to_inspect": (("in_progress",), SALESPERSON_GROUP),
    "done": (("to_inspect",), MECHANIC_GROUP),
    "cancelled": (("draft", "confirmed"), SALESPERSON_GROUP),
}


class BikeRental(models.Model):
    _name = "bike.rental"
    _description = "Bike Rental Request"
    _rec_name = "bike_lot_id"
    _order = "start_date desc, id desc"

    customer_id = fields.Many2one(
        "res.partner", 
        string="Client", 
        required=True, 
        ondelete="restrict"
    )

    bike_lot_id = fields.Many2one(
        "stock.lot",
        string="Numéro de série du vélo",
        required=True,
        ondelete="restrict",
        domain=[
            ("bike_usage", "=", "rental"),
            ("product_id.tracking", "=", "serial"),
        ],
    )

    pickup_warehouse_id = fields.Many2one(
        "stock.warehouse", 
        string="Magasin de retrait", 
        ondelete="restrict"
    )

    start_date = fields.Datetime(string="Début", required=True)
    end_date = fields.Datetime(string="Fin", required=True)

    state = fields.Selection(
        [
            ("draft", "Brouillon"),
            ("confirmed", "Confirmée"),
            ("in_progress", "En cours"),
            ("to_inspect", "À contrôler"),
            ("done", "Terminée"),
            ("cancelled", "Annulée"),
        ],
        string="Statut",
        default="draft",
        required=True,
        readonly=True,
        copy=False,
    )
    
    inspection_ids = fields.One2many(
        "bike.rental.inspection",
        "rental_id",
        string="États des lieux",
        copy=False,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("state", "draft") != "draft":
                raise ValidationError(
                    _("Une nouvelle demande doit commencer en brouillon.")
                )
            vals["state"] = "draft"
        return super().create(vals_list)

    def write(self, vals):
        if BOOKING_FIELDS.intersection(vals):
            if not self.env.user.has_group(SALESPERSON_GROUP):
                raise AccessError(
                    _("Seul un vendeur peut modifier les données de réservation.")
                )
            if any(rental.state != "draft" for rental in self):
                raise UserError(
                    _("Les données de réservation sont modifiables uniquement en brouillon.")
                )

        if "state" in vals:
            target_state = vals["state"]
            transition = TRANSITIONS.get(target_state)
            if not transition:
                raise UserError(_("Ce changement de statut n’est pas autorisé."))

            allowed_states, group_xml_id = transition
            if not self.env.user.has_group(group_xml_id):
                raise AccessError(_("Ton rôle ne permet pas cette action."))

            for rental in self:
                if rental.state not in allowed_states:
                    raise UserError(
                        _("Cette action n’est pas autorisée au statut actuel.")
                    )
                if target_state == "in_progress" and not rental._latest_inspection_passed("departure"):
                    raise ValidationError(
                        _("Un contrôle de départ conforme est requis avant de remettre le vélo.")
                    )
                if target_state == "done":
                    if not rental._latest_inspection_passed("return"):
                        raise ValidationError(
                            _("Enregistre un contrôle conforme avant de clôturer la location.")
                        )
                    rental._check_return_maintenance()

        return super().write(vals)

    def _latest_inspection_passed(self, inspection_type):
        self.ensure_one()
        # The seller only needs the outcome to hand over the bicycle.
        latest = self.env["bike.rental.inspection"].sudo().search(
            [("rental_id", "=", self.id), ("inspection_type", "=", inspection_type)],
            order="id desc",
            limit=1,
        )
        return latest.result == "passed"

    def _check_return_maintenance(self):
        self.ensure_one()
        scrap_stage = self.env.ref("maintenance.stage_4", raise_if_not_found=False)
        failed_returns = self.inspection_ids.filtered_domain([
            ("inspection_type", "=", "return"),
            ("result", "=", "failed"),
        ])
        for inspection in failed_returns:
            request = inspection.maintenance_request_id
            if not request.done or request.archive or request.stage_id == scrap_stage:
                raise ValidationError(
                    _("Termine l'intervention de chaque contrôle de retour non conforme avant de valider le vélo.")
                )

    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_start_rental(self):
        self.write({"state": "in_progress"})

    def action_register_return(self):
        self.write({"state": "to_inspect"})

    def action_validate_inspection(self):
        self.write({"state": "done"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    @api.constrains("start_date", "end_date")
    def _check_dates(self):
        for rental in self:
            if rental.start_date >= rental.end_date:
                raise ValidationError(
                    _("La date de fin doit être après la date de début.")
                )

    @api.constrains("bike_lot_id", "state")
    def _check_bicycle_for_rental(self):
        for rental in self:
            if rental.state not in ("draft", "confirmed", "in_progress"):
                continue

            bicycle = rental.bike_lot_id
            if bicycle.bike_usage != "rental" or bicycle.product_id.tracking != "serial":
                raise ValidationError(
                    _("Choisis un vélo suivi par numéro de série et destiné à la location.")
                )

    @api.constrains("state", "bike_lot_id", "pickup_warehouse_id")
    def _check_pickup_stock(self):
        for rental in self:
            if rental.state not in ("confirmed", "in_progress"):
                continue

            warehouse = rental.pickup_warehouse_id
            if not warehouse:
                raise ValidationError(_("Choisis un magasin de retrait."))

            quants = self.env["stock.quant"].search([
                ("lot_id", "=", rental.bike_lot_id.id),
                ("company_id", "=", warehouse.company_id.id),
                ("location_id", "child_of", warehouse.lot_stock_id.id),
                ("location_id.usage", "=", "internal"),
            ])
            if sum(quants.mapped("quantity")) <= 0:
                raise ValidationError(
                    _("Ce vélo n’est pas en stock dans le magasin de retrait.")
                )

    @api.constrains("state", "bike_lot_id", "start_date", "end_date")
    def _check_bicycle_availability(self):
        for rental in self:
            if rental.state not in ("confirmed", "in_progress"):
                continue

            other_rentals = [
                ("id", "!=", rental.id),
                ("bike_lot_id", "=", rental.bike_lot_id.id),
            ]

            if self.search(other_rentals + [("state", "=", "to_inspect")], limit=1):
                raise ValidationError(
                    _("Ce vélo est en attente d’un contrôle de retour.")
                )

            if rental.state == "in_progress":
                if self.search(other_rentals + [("state", "=", "in_progress")], limit=1):
                    raise ValidationError(_("Ce vélo est déjà chez un autre client."))

            if self.search(other_rentals + [
                ("state", "in", ["confirmed", "in_progress"]),
                ("start_date", "<", rental.end_date),
                ("end_date", ">", rental.start_date),
            ], limit=1):
                raise ValidationError(
                    _("Ce vélo est déjà réservé sur une partie de ce créneau.")
                )

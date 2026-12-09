"""Complète la base fictive BikeShopping via odoo shell."""

from datetime import timedelta

from odoo import Command, fields


DEMO_REFERENCE = "BIKESHOPPING-DEMO"
NETWORK_REFERENCE = "BIKESHOPPING-DEMO-RESEAU"
DEMO_MODULES = {"sale_crm", "website_event", "mass_mailing", "hr_recruitment"}


def finish_pickings(pickings):
    for picking in pickings:
        picking.action_assign()
        for move in picking.move_ids:
            if picking.location_id.usage == "supplier":
                move.quantity = move.product_uom_qty
            elif move.quantity < move.product_uom_qty:
                raise RuntimeError(f"Stock insuffisant pour {picking.name}.")
            move.picked = True
        picking.button_validate()
        if picking.state != "done":
            raise RuntimeError(f"Vérifier le transfert {picking.name}.")


def configure_distribution(env, sale, supplier):
    warehouses = env["stock.warehouse"].with_company(sale.company_id)
    first_store = sale.warehouse_id
    central = warehouses.search([
        ("company_id", "=", sale.company_id.id), ("id", "!=", first_store.id),
    ], order="id", limit=1)
    if not central:
        raise RuntimeError("L'entrepôt central du scénario de base est introuvable.")
    first_store.write({"resupply_wh_ids": [Command.link(central.id)]})
    stores = first_store | warehouses.create([
        {
            "name": f"Magasin {number:02d} - Démo",
            "code": f"BDS{number:02d}",
            "company_id": central.company_id.id,
            "resupply_wh_ids": [Command.link(central.id)],
        }
        for number in range(2, 11)
    ])

    accessory = env["product.product"].create({
        "name": "Kit d'éclairage - Démo réseau",
        "default_code": "BS-DEMO-RESEAU-KIT",
        "company_id": central.company_id.id,
        "is_storable": True,
        "seller_ids": [Command.create({"partner_id": supplier.id, "price": 9.0})],
    })
    purchase = env["purchase.order"].create({
        "partner_id": supplier.id,
        "partner_ref": NETWORK_REFERENCE,
        "picking_type_id": central.in_type_id.id,
        "order_line": [Command.create({
            "product_id": accessory.id, "product_qty": 24, "price_unit": 9.0,
        })],
    })
    purchase.button_confirm()
    finish_pickings(purchase.picking_ids)

    rule_values = []
    for store in stores:
        route = store.resupply_route_ids.filtered(lambda r: r.supplier_wh_id == central)
        route.ensure_one()
        rule_values.append({
            "warehouse_id": store.id,
            "location_id": store.lot_stock_id.id,
            "product_id": accessory.id,
            "product_min_qty": 1,
            "product_max_qty": 2,
            "route_id": route.id,
            "trigger": "auto",
        })
    orderpoints = env["stock.warehouse.orderpoint"].create(rule_values)
    orderpoints.action_replenish()
    moves = env["stock.move"].search([
        ("product_id", "=", accessory.id), ("state", "not in", ("done", "cancel")),
    ])
    dispatches = moves.picking_id.filtered(lambda item: item.location_id == central.lot_stock_id)
    receipts = moves.picking_id - dispatches
    finish_pickings(dispatches)
    finish_pickings(receipts)
    stock_by_store = {
        store.code: accessory.with_context(location=store.lot_stock_id.id).qty_available
        for store in stores
    }
    if (
        len(stores) != 10
        or not dispatches
        or len(receipts) != 10
        or any(quantity != 2 for quantity in stock_by_store.values())
    ):
        raise RuntimeError(
            f"Réapprovisionnement incomplet : {len(dispatches)} sortie(s), "
            f"{len(receipts)} réception(s), stock par magasin {stock_by_store}."
        )

    env["stock.warehouse.orderpoint"].create({
        "warehouse_id": central.id,
        "location_id": central.lot_stock_id.id,
        "product_id": accessory.id,
        "product_min_qty": 2,
        "product_max_qty": 24,
        "route_id": central.buy_pull_id.route_id.id,
        "trigger": "auto",
    })
    print(f"Réseau : {purchase.name}, 10 magasins réapprovisionnés, 2 kits chacun.")


def configure_customer_followup(env, sale):
    team = env["crm.team"].create({
        "name": "BikeShopping - Démo commerciale", "company_id": sale.company_id.id,
    })
    lead = env["crm.lead"].create({
        "name": "BikeShopping - Demande d'essai (démo)",
        "type": "lead",
        "partner_id": sale.partner_id.id,
        "user_id": env.ref("base.user_admin").id,
        "team_id": team.id,
        "company_id": sale.company_id.id,
    })
    lead.convert_opportunity(sale.partner_id, team_id=team.id)
    lead.activity_schedule("mail.mail_activity_data_todo", summary="Relancer après l'essai")
    quote = env["sale.order"].create({
        "partner_id": sale.partner_id.id,
        "opportunity_id": lead.id,
        "team_id": team.id,
        "company_id": sale.company_id.id,
        "client_order_ref": "BIKESHOPPING-DEMO-CRM",
        "warehouse_id": sale.warehouse_id.id,
        "order_line": [Command.create({
            "product_id": sale.order_line.product_id.id, "product_uom_qty": 1,
        })],
    })

    start = fields.Datetime.now() + timedelta(days=14)
    event = env["event.event"].create({
        "name": "BikeShopping - Essai de vélos (démo)",
        "company_id": sale.company_id.id,
        "date_begin": start,
        "date_end": start + timedelta(hours=2),
        "date_tz": "Europe/Brussels",
        "seats_limited": True,
        "seats_max": 12,
    })
    event.write({"event_mail_ids": [Command.clear()], "is_published": True})
    signup = env["event.registration"].create({
        "event_id": event.id,
        "name": "Personne inscrite - Démo",
        "email": "bikeshopping-participant@example.invalid",
    })
    signup.action_confirm()

    audience = env["mailing.list"].create({"name": "BikeShopping - Participants démo"})
    contact = env["mailing.contact"].create({
        "name": signup.name, "email": signup.email, "list_ids": [Command.link(audience.id)],
    })
    campaign = env["mailing.mailing"].create({
        "subject": "BikeShopping - Suivi après l'essai (démo)",
        "email_from": "bikeshopping@example.invalid",
        "mailing_model_id": env["ir.model"]._get_id("mailing.list"),
        "contact_list_ids": [Command.link(audience.id)],
        "body_arch": "<p>Merci pour votre participation à l'essai de vélos BikeShopping.</p>",
    })
    if (
        lead.type != "opportunity" or quote.opportunity_id != lead
        or signup.state != "open" or event.seats_available != 11 or not event.is_published
        or campaign.state != "draft" or campaign._get_recipients() != [contact.id]
    ):
        raise RuntimeError("Le suivi CRM, l'inscription ou le ciblage est incomplet.")
    print(f"CRM : opportunité et devis {quote.name}. Événement : 1 inscrit. Campagne : 1 destinataire fictif.")


def configure_recruitment(env, company):
    rental_users = env["res.users"].search([
        ("login", "in", ("bikeshopping-demo-vente", "bikeshopping-demo-atelier")),
    ])
    if len(rental_users) != 2:
        raise RuntimeError("Les comptes vendeur et mécanicien de démo doivent exister.")
    # Odoo can extend existing internal accounts with new app groups at installation.
    rental_users.write({"groups_id": [
        Command.unlink(env.ref(f"hr_recruitment.group_hr_recruitment_{role}").id)
        for role in ("manager", "user", "interviewer")
    ]})
    recruiter = env["res.users"].with_context(no_reset_password=True).create({
        "name": "Recrutement BikeShopping - Démo",
        "login": "bikeshopping-demo-rh",
        "company_id": company.id,
        "company_ids": [Command.set(company.ids)],
        "groups_id": [Command.set([
            env.ref("base.group_user").id,
            env.ref("hr_recruitment.group_hr_recruitment_user").id,
            env.ref("bike_retail_base.group_bike_hr").id,
        ])],
    })
    job = env["hr.job"].create({
        "name": "Technicien bicyclettes - Démo",
        "company_id": company.id,
        "user_id": recruiter.id,
        "no_of_recruitment": 1,
    })
    stages = env["hr.recruitment.stage"].create([
        {"name": name, "sequence": sequence, "job_ids": [Command.link(job.id)], "hired_stage": hired}
        for name, sequence, hired in [
            ("Démo - Dossier reçu", 0, False),
            ("Démo - Entretien atelier", 1, False),
            ("Démo - Candidature retenue", 2, True),
        ]
    ])
    candidate = env["hr.candidate"].with_user(recruiter).create({
        "partner_name": "Candidature fictive BikeShopping",
        "email_from": "bikeshopping-candidat@example.invalid",
    })
    applicant = env["hr.applicant"].with_user(recruiter).create({
        "candidate_id": candidate.id, "job_id": job.id, "stage_id": stages[0].id,
    })
    applicant.stage_id = stages[1]
    applicant.stage_id = stages[2]
    if not applicant.date_closed:
        raise RuntimeError(f"La candidature n'est pas clôturée à l'étape {applicant.stage_id.name}.")
    if any(applicant.with_user(user).has_access("read") for user in rental_users):
        raise RuntimeError("Les comptes de location de démo ne doivent pas avoir accès aux candidatures.")
    print("Recrutement : candidature fictive retenue par le compte RH, lecture refusée aux comptes de location.")


def verify_accounting(sale):
    company = sale.company_id
    invoice = sale.invoice_ids.filtered(lambda move: move.state == "posted" and move.move_type == "out_invoice")
    invoice.ensure_one()
    lines = invoice.line_ids
    delivered = sale.picking_ids.move_line_ids.filtered(lambda line: line.state == "done")
    if (
        company.account_fiscal_country_id.code != "BE" or not company.chart_template.startswith("be_")
        or invoice.journal_id.type != "sale"
        or not company.currency_id.is_zero(sum(lines.mapped("balance")))
        or not {"asset_receivable", "income"}.issubset(lines.account_id.mapped("account_type"))
        or not lines.tax_line_id
        or "BS-DEMO-VENTE-001" not in delivered.lot_id.mapped("name")
    ):
        raise RuntimeError("Vérifier la localisation belge et l'écriture de la facture fictive.")
    print(f"Comptabilité : {invoice.name}, journal {invoice.journal_id.code}, écriture et livraison vérifiées.")


def load_operations_demo(env):
    installed = set(env["ir.module.module"].search([
        ("name", "in", list(DEMO_MODULES)), ("state", "=", "installed"),
    ]).mapped("name"))
    if installed != DEMO_MODULES:
        raise RuntimeError(f"Applications à installer : {', '.join(sorted(DEMO_MODULES - installed))}.")
    sale = env["sale.order"].search([
        ("company_id", "=", env.company.id), ("client_order_ref", "=", DEMO_REFERENCE),
    ], limit=1)
    if not sale:
        raise RuntimeError("Charger d'abord scripts/load_demo.py sur la base de test.")
    verify_accounting(sale)
    purchases = env["purchase.order"]
    if purchases.search_count([
        ("company_id", "=", env.company.id), ("partner_ref", "=", NETWORK_REFERENCE),
    ]):
        print("Le réseau, le suivi commercial et le recrutement de démo sont déjà chargés.")
        return
    supplier = purchases.search([
        ("company_id", "=", env.company.id), ("partner_id.name", "=", "Fournisseur BikeShopping - Démo"),
    ], order="id", limit=1).partner_id
    supplier.ensure_one()
    configure_distribution(env, sale, supplier)
    configure_customer_followup(env, sale)
    configure_recruitment(env, sale.company_id)


load_operations_demo(env)
env.cr.commit()

"""Crée des exemples fictifs CRM, événements et recrutement sans envoi d'e-mail."""

from datetime import timedelta

from odoo import fields


NAMESPACE = "bikeshopping_business_demo"


def owned(env, model, key, values):
    identifier = f"{NAMESPACE}.{key}"
    record = env.ref(identifier, raise_if_not_found=False)
    if record:
        if record._name != model:
            raise RuntimeError(f"Identifiant {identifier} associé au mauvais modèle.")
        return record, False
    record = env[model].with_context(
        mail_create_nosubscribe=True, mail_create_nolog=True, tracking_disable=True,
        install_mode=True,
    ).create(values)
    env["ir.model.data"].create({
        "module": NAMESPACE, "name": key, "model": model,
        "res_id": record.id, "noupdate": True,
    })
    return record, True


def load_business_demo(env):
    required = ("crm", "event", "hr_recruitment")
    installed = set(env["ir.module.module"].search([
        ("name", "in", required), ("state", "=", "installed"),
    ]).mapped("name"))
    if set(required) != installed:
        raise RuntimeError("Installer d'abord CRM, Événements et Recrutement.")

    created = {}

    def create(model, key, values):
        record, is_new = owned(env, model, key, values)
        created[model] = created.get(model, 0) + int(is_new)
        return record

    contacts = []
    for key, name, company in [
        ("client_a", "Client Démo A", False),
        ("client_b", "Client Démo B", False),
        ("company_a", "Entreprise Démo Mobilité", True),
        ("company_b", "Entreprise Démo Cyclisme", True),
    ]:
        contacts.append(create("res.partner", key, {
            "name": name, "is_company": company, "customer_rank": 1,
        }))

    stages = env["crm.stage"].search([], order="sequence, id")
    if len(stages) < 3:
        raise RuntimeError("Le pipeline CRM doit disposer d'au moins trois étapes.")
    leads = []
    for index, (name, customer, amount) in enumerate([
        ("Vélos pour une équipe - Démo", contacts[2], 8500),
        ("Flotte de vélos urbains - Démo", contacts[3], 4200),
        ("Vélo électrique client - Démo", contacts[0], 2200),
    ]):
        leads.append(create("crm.lead", f"lead_{index + 1}", {
            "name": name, "type": "opportunity", "partner_id": customer.id,
            "expected_revenue": amount, "stage_id": stages[index].id,
        }))

    product = env.ref("bikeshopping_catalog_demo.product_ACC_01", raise_if_not_found=False)
    if not product or "opportunity_id" not in env["sale.order"]._fields:
        raise RuntimeError("Charger le catalogue de démo et activer l'intégration CRM/Ventes.")
    create("sale.order", "crm_quotation", {
        "partner_id": contacts[2].id, "opportunity_id": leads[0].id,
        "client_order_ref": "BS-MOCK-CRM-QUOTE",
        "order_line": [(0, 0, {"product_id": product.id, "product_uom_qty": 2})],
    })

    now = fields.Datetime.now()
    events = []
    for index, (name, start_days, capacity) in enumerate([
        ("Essai de vélos urbains - Démo", 20, 20),
        ("Balade découverte - Démo", 35, 30),
    ]):
        start = now + timedelta(days=start_days)
        events.append(create("event.event", f"event_{index + 1}", {
            "name": name, "date_begin": start, "date_end": start + timedelta(hours=3),
            "date_tz": "Europe/Brussels", "seats_limited": True, "seats_max": capacity,
            "event_mail_ids": [(5, 0, 0)],
        }))
    for index, (event, contact) in enumerate([
        (events[0], contacts[0]), (events[0], contacts[1]),
        (events[1], contacts[0]), (events[1], contacts[1]),
    ]):
        create("event.registration", f"registration_{index + 1}", {
            "event_id": event.id, "partner_id": contact.id, "name": contact.name,
        })

    jobs = []
    for index, name in enumerate(["Vendeur vélo - Démo", "Mécanicien cycle - Démo"]):
        jobs.append(create("hr.job", f"job_{index + 1}", {"name": name}))
    job_stages = env["hr.recruitment.stage"].search([], order="sequence, id")
    if len(job_stages) < 2:
        raise RuntimeError("Le recrutement doit disposer d'au moins deux étapes.")
    for index, (name, job) in enumerate([
        ("Candidat Démo A", jobs[0]), ("Candidat Démo B", jobs[0]),
        ("Candidat Démo C", jobs[1]), ("Candidat Démo D", jobs[1]),
    ]):
        candidate = create("hr.candidate", f"candidate_{index + 1}", {"partner_name": name})
        create("hr.applicant", f"applicant_{index + 1}", {
            "candidate_id": candidate.id, "job_id": job.id,
            "stage_id": job_stages[index % 2].id,
        })
    print("Exemples créés :", created)
    print("Aucune adresse e-mail ni relance automatique n'a été créée pour ces exemples.")


load_business_demo(env)
env.cr.commit()

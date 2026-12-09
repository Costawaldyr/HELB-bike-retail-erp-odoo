# Analyse de couverture Odoo 18 Community

Ce relevé s'appuie sur le cahier des charges et les réponses du client. La présence des addons listés a été contrôlée dans l'image `odoo:18.0`.

| Exigence | App ou fonction disponible | Réglage ou écart | Validation attendue |
| --- | --- | --- | --- |
| Caisses des dix magasins | `point_of_sale`, Inventaire | Configurer les caisses, emplacements et journaux. Le contrôle de livraison ne suffit pas à bloquer l'encaissement en caisse : le parcours POS reste à protéger et tester. | Vente et clôture de session, stock du bon magasin et écriture de caisse. |
| Vitrine, boutique, livraison et retrait | `website_sale`, `website_sale_stock`, `website_sale_collect`, `delivery` | Publier un catalogue sélectif, régler livraison et retrait, tester le stock pris en compte. | Deux commandes, en livraison et en retrait, avec comparaison des frais et du magasin. |
| Devis B2B, HT/TTC et régimes spécifiques | `sale_management`, positions fiscales de `account` | Configurer prix, positions fiscales, catalogue et stock dédié. | Devis → livraison → facture dans les scénarios B2C et B2B convenus. |
| Leasing avec option d'achat B2B | Devis et facture dans Ventes et Facturation | Définir les termes et échéances. Tester la couverture des documents natifs pour le cas retenu. | Contrat fictif, facture périodique et simulation de levée d'option. |
| Achats, réapprovisionnement et transferts | `purchase_stock`, Inventaire | Une centrale, dix magasins, routes et règles de réapprovisionnement. | Commande, réception et transfert tracé du même numéro. |
| Montage depuis des pièces | `mrp` | Nomenclature et ordre de fabrication pour un modèle standard. | Consommation des composants et entrée en stock du vélo numéroté. |
| SAV et entretien des vélos clients | `repair`, `maintenance` | Configurer l'historique par numéro et vérifier le lien entre maintenance et disponibilité. | Réparation et révision visibles à partir du vélo client. |
| Location au comptoir et contrôles | `bike_retail_base`, `bike_retail_rental` | Base et Rental installés. Tests sous Odoo sur les deux rôles, le créneau et les deux états des lieux. Le cas concurrent reste à traiter. | Le vendeur confirme, remet et enregistre le retour. Le mécanicien saisit le départ et le retour, puis clôture. Tester le chevauchement, la non-conformité et un rôle insuffisant. |
| Entretien du parc après location | `maintenance`, lien depuis `bike_retail_rental` | Une intervention corrective est ouverte depuis chaque contrôle de retour non conforme. L'intervention terminée et un nouveau contrôle conforme conditionnent la remise en circulation. | Laisser l'intervention ouverte puis au rebut et vérifier le blocage. Passer à Réparé, valider le nouveau contrôle et vérifier qu'une réservation peut être confirmée. |
| Location en ligne, tarifs, caution et dégâts | Boutique, Facturation, addon Rental du groupe | Tarifs par jour, semaine et 30 jours calculés, hypothèses à valider. `sale_renting` est absent de l'image. Le flux web et les opérations financières restent à réaliser. | Même disponibilité web/comptoir, montants de location, caution, restitution et facture de dégâts. |
| CRM, événements et campagnes | `crm`, `event`, `mass_mailing` | Configurer équipes, événements, destinataires et relances. | Piste → devis, inscription et ciblage de contacts fictifs. |
| Enquêtes post-vente et post-entretien | `survey`, `base_automation` | Préparer le questionnaire et les déclencheurs. | Une enquête par événement métier vers un destinataire de test. |
| Recrutement | `hr_recruitment` | Configurer les étapes par poste et l'accès RH. | Candidature fictive suivie jusqu'à la décision. |
| Factures et comptabilisation | `account`, `l10n_be` | Valider plan comptable et journaux de démo. L'image ne contient pas `account_accountant` ni `account_reports`. | Facture validée et écriture retrouvée pour le flux d'examen. |
| Numéros, état seconde main et affectation | Inventaire, champ `bike_usage` | Une livraison liée à une commande de vente refuse un numéro affecté à la location ; une location active bloque la réaffectation. Caisse, web et accès concurrents restent à vérifier ; renseigner l'état et les documents de seconde main. | Vérifier les canaux et la bascule d'un vélo libre. |
| VIP et statistiques de location | `sale_loyalty`, vues Odoo, squelette VIP du groupe | Calculer le seuil strict de 3 000 €, la remise de 1 % et le taux d'occupation selon la définition validée. | Tester seuil, avoirs, canaux et taux calculé à la main. |
| Droits par rôle | Groupes natifs et groupes BikeShopping | Vérifier les cumuls de droits. Définir les règles par magasin ou portefeuille. | Tests avec comptes vendeur, mécanicien, comptable, RH et direction. |

Voir les [schémas et étapes métier](../02-business-processes/README.md).

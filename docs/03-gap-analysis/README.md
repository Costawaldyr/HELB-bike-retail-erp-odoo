# Analyse de couverture Odoo 18 Community

Ce relevé s'appuie sur le cahier des charges et les réponses du client. La présence des addons listés a été contrôlée dans l'image `odoo:18.0`.

| Exigence | App ou fonction disponible | Réglage ou écart | Validation attendue |
| --- | --- | --- | --- |
| Caisses des dix magasins | `point_of_sale`, Inventaire | Configurer les caisses, emplacements et journaux. Le contrôle de livraison ne suffit pas à bloquer l'encaissement en caisse : le parcours POS reste à protéger et tester. | Vente et clôture de session, stock du bon magasin et écriture de caisse. |
| Vitrine, boutique, livraison et retrait | `website_sale`, `website_sale_stock`, `website_sale_collect`, `delivery` | Publier un catalogue sélectif, régler livraison et retrait, tester le stock pris en compte. | Deux commandes, en livraison et en retrait, avec comparaison des frais et du magasin. |
| Devis B2B, HT/TTC et régimes spécifiques | `sale_management`, positions fiscales de `account` | Configurer prix, positions fiscales, catalogue et stock dédié. | Devis → livraison → facture dans les scénarios B2C et B2B convenus. |
| Leasing avec option d'achat B2B | Devis et facture dans Ventes et Facturation | Définir les termes et échéances. Tester la couverture des documents natifs pour le cas retenu. | Contrat fictif, facture périodique et simulation de levée d'option. |
| Achats, réapprovisionnement et transferts | `purchase_stock`, Inventaire | Dix magasins de démo alimentés par la centrale, avec routes entre entrepôts et règles min/max. La centrale a une règle d'achat et un fournisseur pour le kit d'éclairage. | Réception fournisseur, sorties de la centrale et réceptions des dix magasins validées. Le scénario de base permet aussi de vérifier la traçabilité du même numéro de série. |
| Montage depuis des pièces | `mrp` | Nomenclature et ordre de fabrication pour un modèle standard. | Consommation des composants et entrée en stock du vélo numéroté. |
| SAV et entretien des vélos clients | `repair`, `maintenance` | Configurer l'historique par numéro et vérifier le lien entre maintenance et disponibilité. | Réparation et révision visibles à partir du vélo client. |
| Location au comptoir et contrôles | `bike_retail_base`, `bike_retail_rental` | Les changements d'état de location d'un même vélo sont sérialisés dans PostgreSQL. Odoo réessaie les transactions concurrentes dont l'état est devenu obsolète. | Tests des rôles, créneaux, contrôles et deux transactions concurrentes. |
| Entretien du parc après location | `maintenance`, lien depuis `bike_retail_rental` | Une intervention corrective est ouverte depuis chaque contrôle de retour non conforme. L'intervention terminée et un nouveau contrôle conforme conditionnent la remise en circulation. | Laisser l'intervention ouverte puis au rebut et vérifier le blocage. Passer à Réparé, valider le nouveau contrôle et vérifier qu'une réservation peut être confirmée. |
| Location en ligne, tarifs, caution et dégâts | Boutique, Facturation, addon Rental du groupe | Tarifs par jour, semaine et 30 jours calculés, hypothèses à valider. `sale_renting` est absent de l'image. Le flux web et les opérations financières restent à réaliser. | Même disponibilité web/comptoir, montants de location, caution, restitution et facture de dégâts. |
| CRM, événements et campagnes | `sale_crm`, `website_event`, `mass_mailing` | Équipe de démo, piste convertie en opportunité et devis lié, activité de relance. Événement local publié avec une inscription, puis campagne en brouillon ciblant ce participant fictif. | Vérifier le devis depuis l'opportunité, la place occupée et le destinataire de la campagne. |
| Enquêtes post-vente et post-entretien | `survey`, `base_automation` | Préparer le questionnaire et les déclencheurs. | Une enquête par événement métier vers un destinataire de test. |
| Recrutement | `hr_recruitment` | Poste de technicien, étapes propres au poste et candidature fictive suivie de la réception à la décision par le compte RH. | La décision a une date de clôture et les comptes de location de démo ne peuvent pas lire la candidature. |
| Factures et comptabilisation | `account`, `l10n_be` | Localisation belge et journal des ventes vérifiés sur la facture du parcours de démo. | Facture comptabilisée liée à la vente et livrée avec le bon numéro. Écriture équilibrée avec compte client, produit et TVA. |
| Numéros, état seconde main et affectation | Inventaire, champ `bike_usage` | Une livraison liée à une commande de vente refuse un numéro affecté à la location ; une location active bloque la réaffectation. Caisse, web et accès concurrents restent à vérifier ; renseigner l'état et les documents de seconde main. | Vérifier les canaux et la bascule d'un vélo libre. |
| VIP et statistiques de location | `sale_loyalty`, vues Odoo, squelette VIP du groupe | Calculer le seuil strict de 3 000 €, la remise de 1 % et le taux d'occupation selon la définition validée. | Tester seuil, avoirs, canaux et taux calculé à la main. |
| Droits par rôle | Groupes natifs et groupes BikeShopping | Vérifier les cumuls de droits. Définir les règles par magasin ou portefeuille. | Tests avec comptes vendeur, mécanicien, comptable, RH et direction. |

## Avancement fonctionnel de la base de test

- **7 chantiers couverts dans la démo** — achats et stock, montage, location au comptoir, maintenance du parc, CRM et événements, recrutement, comptabilisation.
- **3 chantiers partiels** — location en ligne et gestion financière, affectation et état des vélos, droits par rôle et par magasin.
- **7 chantiers à réaliser** — caisses, boutique, devis B2B, leasing, SAV client, enquêtes automatisées, VIP et statistiques de location.

Avec un point par chantier couvert et un demi-point par chantier partiel, la base de test couvre **8,5 points sur 17, soit 50 %**. Les données de réseau, CRM et recrutement sont fictives. Les étapes pour reproduire les validations figurent dans le [scénario de démonstration](../demo-scenario.md).

Voir les [schémas et étapes métier](../02-business-processes/README.md).

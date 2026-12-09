# Avancement BikeShopping — 9 décembre 2026

Évaluation indicative du périmètre visible dans ce dépôt et sur la base de test locale. Elle ne comptabilise pas un éventuel travail de l'équipe absent de cette base ou du clone. Une application Odoo simplement disponible ne vaut pas fonctionnalité validée.

## Fonctionnalités et livrables

**Fait** : scénario vérifié sur la base de test ; **partiel** : base existante mais critères incomplets ; **à faire** : aucun parcours complet vérifié. Chaque ligne compte une fois dans l'estimation, quel que soit son effort.

| Domaine | Exigence | État observé |
|---|---|---|
| Vente | Caisses des dix magasins | Partiel : module disponible, caisses et parcours à configurer et tester. |
| Vente | Site vitrine et e-commerce | Partiel : 22 accessoires et pièces publiés, livraison et retrait configurés ; commande complète, vélos et promotions à valider. |
| Vente | Devis et flux B2B | Partiel : module Ventes et une vente fictive ; fiscalité et flux B2B dédiés à vérifier. |
| Vente | Leasing B2B / option d'achat | À faire : contrat, échéances et traitement à définir. |
| Stock | Stock synchronisé entre magasins et web | Partiel : centrale et un magasin fictif, numéros de série et transfert ; autres magasins et web à traiter. |
| Stock | Réapprovisionnement automatique | Partiel : centrale liée aux dix magasins ; seuils, règles et flux automatiques à tester. |
| Atelier | Achat de pièces et montage | Fait : réception, nomenclature et deux montages fictifs vérifiés. |
| Atelier | SAV, révisions et réparations des vélos clients | À faire : parcours et historique client à valider. |
| Location | Réservation au comptoir | Partiel : vélo précis et contrôles vérifiés ; concurrence et annulation à approfondir. |
| Location | Réservation en ligne | À faire : flux web et disponibilité partagée à développer et tester. |
| Location | Tarifs jour, semaine et mois | Partiel : tarifs jour, semaine et 30 jours calculés et figés à la confirmation ; règles à valider avec le client et à relier à la facturation. |
| Location | Contrôles départ/retour et intervention | Fait : scénario et règles d'atelier testés, dont retour non conforme et rebut. |
| Location | Caution, remboursement et facturation des dégâts | À faire : règles et opérations financières à définir et tester. |
| CRM | Pistes et opportunités | Fait : opportunités et devis lié disponibles ; changement d'étape et création d'un devis testés. |
| CRM | Événements et suivi | Partiel : deux événements et leurs inscriptions ; rappels et suivi restent à valider. |
| Marketing | Campagnes ciblées | À faire : configuration et démonstration fictive. |
| Marketing | Enquêtes après vente et entretien | À faire : questionnaires et déclencheurs. |
| RH | Recrutement et candidatures | Partiel : postes et candidatures fictifs, changement d'étape testé ; accès RH à vérifier. |
| Vélo | Numéro et affectation vente/location | Partiel : numéros, location et contrôle de livraison de vente ; caisse, web et concurrence à compléter. |
| Client | VIP après 3 000 €, remise 1 % | Partiel : statut automatique sur factures comptabilisées et avoirs, seuil paramétrable et testé ; assiette à valider et remise à implémenter. |
| Sécurité | Droits des cinq profils | Partiel : rôles location testés ; autres profils et données sensibles à vérifier. |
| Vélo | Seconde main, état et documents | Partiel : état et documents par numéro de série testés ; tailles et filtres restent à configurer. |
| Indicateurs | Taux d'occupation de la flotte | À faire : définition et calcul à valider. |
| Livrable | GAP analysis et schémas de flux | Partiel : premières versions présentes, relecture et validation nécessaires. |
| Livrable | Flux intégré et comptabilisation | Partiel : achat/montage/vente/facture et location testés ; partie financière de location manquante. |
| Livrable | Guides, démo et défense | Partiel : installation et scénario documentés ; guide complet et répétition collective à terminer. |

## Estimation de couverture

Sur ces 26 lignes : 3 faites, 16 partielles et 7 à faire. En comptant arbitrairement 1 point par ligne faite, 0,5 par ligne partielle et 0 par ligne à faire, on obtient **11 / 26 ≈ 42 %**. C'est un indicateur grossier de couverture fonctionnelle, pas une mesure du temps restant : les lignes ont des tailles différentes, leur état dépend des preuves disponibles et certaines fonctionnalités peuvent déjà exister chez d'autres membres du groupe.

## Prochaines priorités

1. Empêcher la vente d'un vélo de location avant encaissement en caisse, tester le web et sécuriser les réservations concurrentes.
2. Valider les règles tarifaires proposées, définir la caution et la facturation avec le groupe ou le client, puis implémenter et tester les opérations financières.
3. Configurer les magasins, les caisses et les réapprovisionnements ; démontrer le stock par magasin.
4. Répartir entre membres les flux B2B, e-commerce, CRM, recrutement, VIP et documentation, puis intégrer et répéter le scénario avant le 17 décembre.

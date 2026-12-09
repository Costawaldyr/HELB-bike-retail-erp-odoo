# Parcours de vente et de caisse — lot `feat/commerce-parcours`

## État des vérifications

Ce document sépare les vérifications faites par lecture du code et les essais réellement exécutés. Les tests automatisés Odoo ont été exécutés dans une base neuve `commerce_parcours_test`, avec Compose isolé, et ont réussi. Aucun parcours d’interface POS/boutique ni paiement n’a été exécuté.

| Parcours | Présent dans le code | Vérification interface | Vérification automatisée de ce lot |
|---|---|---|---|
| POS : vélo affecté à la vente | Contrôle du numéro avant ajout/validation du paiement et contrôle serveur à l’enregistrement ; la livraison bloque aussi un numéro marqué location. | Non exécutée. | Réussi : test serveur pour numéro vente/location, doublon, quantité et remboursement négatif. |
| POS : paiement, remboursement, clôture | Odoo POS fournit ces opérations, mais aucun orchestrateur de parcours/terminal fictif dédié au projet. | Non exécutée ; aucun terminal de test disponible dans cet environnement. | Aucun test de session POS, paiement, remboursement ou clôture ajouté/exécuté. |
| Web : livraison / retrait | La quantité affichée est bornée par les numéros vente disponibles à l’entrepôt concerné ; les tests du module couvrent des stocks fictifs vente/location et deux modes de livraison. | Non exécutée. | Réussi : tests transactionnels Odoo sur stock fictif et commande livraison/retrait ; la réservation exacte du lot dans un picking réel reste non vérifiée. |
| Remise VIP en POS | Aucune application de la remise VIP dans la caisse. La remise 1 % existe sur les lignes `sale.order` (devis et commandes web authentifiées avec le client VIP). | Non exécutée. | 7 tests Odoo post-install passent ; couverture vente/VIP et statut après avoir, aucun test ne valide la remise POS. |
| B2B | Le script de démo existant crée des entreprises, des opportunités et un devis lié au CRM. | Non exécutée. | Pas de scénario complet devis → livraison → facture exécuté. |

Commande utilisée : `docker compose -p commerce-parcours-test run --rm odoo --stop-after-init -d commerce_parcours_test -i bike_retail_base,bike_retail_vip,bike_retail_website --test-enable --test-tags /bike_retail_base,/bike_retail_vip,/bike_retail_website --without-demo=all`. Résultat Odoo : 7 tests post-install, 0 échec, 0 erreur. La base et les volumes de test sont distincts des volumes `bikeshopping_db` et `bikeshopping_odoo` de l’instance existante.

## Caisse : scénario à exécuter avec des données fictives

1. Créer deux vélos sérialisés fictifs, un avec `bike_usage = sale`, l’autre avec `bike_usage = rental`, et les rendre disponibles dans le stock du point de vente.
2. Dans une session POS de test, ajouter le vélo vente, ouvrir l’écran de paiement, saisir un paiement manuel « Test » et valider. Vérifier le numéro utilisé dans le transfert.
3. Créer une seconde commande avec le vélo location. Le contrôle doit refuser l’ajout de la ligne de paiement et afficher le message de numéro à contrôler. Réessayer la validation si le client POS permet de contourner le premier contrôle : le contrôle serveur doit encore refuser l’ordre.
4. Rembourser la commande du vélo vente via le flux natif POS, en utilisant le même moyen de paiement fictif. Vérifier le retour de stock et le numéro concerné.
5. Fermer et valider la session POS. Contrôler les écritures et le statut de rapprochement du paiement fictif avant toute clôture comptable.

Un paiement manuel ne simule pas l’autorisation d’un terminal bancaire. Ne saisir aucune carte réelle. Le contrôle client appelle le serveur avant le paiement et échoue fermé si le serveur est indisponible ; le garde serveur est le dernier filet pour une commande synchronisée. Les remboursements négatifs ne sont pas filtrés par le contrôle de numéro de vente.

## Boutique : lots et réservation

Les pages web limitent le stock vendable aux lots sérialisés marqués vente/available dans le dépôt choisi. Pour démontrer le retrait, créer un transporteur `in_store` lié à un dépôt de retrait qui ne contient qu’un lot location : la disponibilité doit être nulle et l’ajout au panier refusé. Ajouter ensuite un lot vente dans ce dépôt et répéter. Pour la livraison, répéter avec l’entrepôt du site, avec un lot vente et un lot location concurrents.

Limite à résoudre avant mise en production : le test actuel valide la disponibilité et la confirmation de panier, mais ne prouve pas qu’un picking réel réserve le numéro de série vente. La réservation standard d’Odoo peut sélectionner un autre lot si des lots vente/location partagent le même produit. Le contrôle à la livraison rejette un lot location, ce qui empêche sa livraison comme vente mais ne garantit pas une réservation fluide. Faire un essai d’assignation de picking et vérifier `stock.move.line.lot_id` pour livraison et retrait avant de publier des vélos sérialisés.

## Remise VIP et avoirs

La remise web/vente applique 1 % de façon multiplicative après la remise de base : 10 % devient 10,9 % effectif. La ligne garde la remise de base et réappliquer le calcul ne compose pas un second 1 %. Le changement de partenaire restaure le taux de base puis recalcule l’éligibilité. Les articles de livraison et les lignes de récompense sont exclus. Le statut VIP est fondé sur les factures et avoirs clients comptabilisés de la société ; un avoir diminue le total et peut retirer le statut.

Ce calcul n’est pas branché à `pos.order` ni à l’écran de caisse. Le traitement des changements de client, remises manuelles, coupons et remboursements POS n’est donc pas assuré par cette remise web. Ne pas annoncer la remise VIP en caisse tant que le flux POS dédié et ses tests d’interface ne sont pas développés.

## Parcours B2B à démontrer

Utiliser une entreprise fictive « Entreprise Démo Mobilité » créée par les données de démo. Dans Ventes, créer un devis avec adresse de livraison de test, lignes de produits disponibles et conditions de paiement de démonstration ; confirmer le devis, affecter le numéro vente du vélo au transfert, valider la livraison, puis créer et comptabiliser la facture. Vérifier que la facture porte l’entreprise comme client commercial et que son avoir éventuel réduit le cumul VIP.

Hypothèses fiscales à confirmer avec le responsable comptable : société établie en Belgique, vente domestique B2B soumise au taux standard de TVA belge (21 % supposé pour l’exemple), numéros de TVA des deux sociétés valides, aucune exonération ni autoliquidation, et livraison dans le même pays. La configuration fiscale et les comptes de produits/TVA doivent être confirmés avant de comptabiliser quoi que ce soit. La démo doit rester dans une base de test et utiliser des partenaires, adresses et paiements fictifs.

## Limites / suite nécessaire

- Développer une remise VIP POS idempotente couvrant sélection/changement de client, remise manuelle, promotions et avoirs, puis tester le rendu total avant paiement.
- Exécuter le parcours POS complet avec paiement manuel fictif, remboursement et fermeture de session sur une base de test Odoo.
- Faire réserver le lot vente explicitement sur les transferts web et vérifier le numéro sérialisé pour livraison et retrait.
- Exécuter le parcours B2B complet sur une base fiscalement configurée en test et faire confirmer le régime TVA par le responsable comptable.

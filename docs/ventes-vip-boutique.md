# Ventes VIP, caisse et boutique

## Remise VIP

Sur les devis et commandes du module Ventes, une ligne positive d'un client VIP reçoit 1 % sur son prix après la remise de ligne existante. Par exemple, une remise de 10 % suivie de l'avantage VIP donne une remise totale de 10,9 %. La remise de base est conservée pour éviter de cumuler plusieurs fois l'avantage lors des réévaluations. Un changement manuel du champ de remise représente une nouvelle remise de base. Le changement de client réévalue les devis et les commandes sont vérifiées avant confirmation. Les frais de livraison et lignes de récompense sont exclus.

Le statut VIP réutilise le seuil et le cumul des factures et avoirs comptabilisés existants. L'avantage est disponible pour les commandes du module Ventes, y compris les paniers web basés sur `sale.order` lorsque le partenaire VIP est connu au moment de la mise à jour. La caisse ne calcule pas encore l'avantage VIP. Les promotions complexes, devis historiques et changements de liste de prix exigent des tests supplémentaires avant leur utilisation.

## Caisse

Avant d'ajouter un mode de paiement, d'envoyer une demande au terminal ou de valider la commande, la caisse interroge le serveur sur les numéros de série. Un numéro inconnu, absent ou associé à la location bloque le paiement d'une ligne positive. Les remboursements restent possibles. Le serveur vérifie également les numéros lors du traitement final de la commande. Cette vérification exige une connexion au serveur. Tester le terminal de paiement réel et le parcours complet en interface avant une mise en service.

## Boutique

Installer `bike_retail_website` avec `bike_retail_vip` et `bike_retail_base` sur une base de test. Pour un vélo suivi par numéro et affecté au parc de vente ou de location, le stock affiché et le contrôle de panier ne comptent que les exemplaires vendables et disponibles dans l'entrepôt correspondant, après déduction des réservations. Le retrait utilise l'entrepôt du magasin sélectionné.

Deux commandes fictives d'accessoires ont été testées par les méthodes de panier et de vérification avant paiement, puis confirmées avec livraison à domicile et retrait. Aucun paiement réel n'est réalisé par ces tests. La réservation automatique Odoo peut encore sélectionner un numéro de location pour un produit regroupant les deux usages. Le script de démo garde donc les vélos non publiés tant que cette affectation n'est pas résolue. La réservation de location sur le web reste à développer et tester.

## Vérification

Sur une base de test séparée, installer les trois modules et exécuter les tests Odoo avec les étiquettes `/bike_retail_base,/bike_retail_vip,/bike_retail_website`. Les tests couvrent le seuil VIP, le cumul avec une remise de ligne, la sélection d'un numéro en caisse, le stock web et les deux modes de livraison. Les scénarios du navigateur et d'un terminal de paiement restent à valider.

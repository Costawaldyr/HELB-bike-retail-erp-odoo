# Scénario de démonstration BikeShopping

## Préparation de la base locale

Sur une base de test de BikeShopping créée sans données de démonstration, utiliser le `README-Docker.md` pour démarrer la pile. Exécuter les commandes suivantes dans PowerShell depuis le dossier contenant `compose.yaml`.

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i bike_retail_base,bike_retail_rental,purchase_stock,mrp,repair,maintenance --without-demo=all --no-http --stop-after-init
docker compose restart odoo
~~~

Charger l'exemple fictif avec l'ORM Odoo. Le script s'arrête si la commande identifiée par la référence `BIKESHOPPING-DEMO` existe déjà.

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/load_demo.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
~~~

Le script confirme et enregistre des opérations, y compris une facture client. L'exécuter sur une base de test. Les références des documents sont affichées à la fin.

Pour consulter les numéros dans l'interface, activer **Inventaire → Configuration → Paramètres → Lots et numéros de série**. Pour parcourir la démo avec l'administrateur local, lui attribuer les groupes **Bike Retail / Salesperson** et **Bike Retail / Mechanic** dans **Paramètres → Utilisateurs et sociétés → Utilisateurs**.

## Parcours achat, montage et vente

1. Dans **Achats → Commandes → Bons de commande**, retrouver le fournisseur **Fournisseur BikeShopping - Démo**. La commande achète deux cadres et quatre roues. Ouvrir la réception associée et vérifier son état terminé.
2. Dans **Fabrication → Opérations → Ordres de fabrication**, rechercher **Vélo urbain - Démo**. Deux ordres terminés consomment chacun un cadre et deux roues et attribuent un numéro de série à un vélo.
3. Dans **Inventaire → Opérations → Transferts**, retrouver les transferts vers **Magasin Bruxelles - Démo**. Les deux numéros sont **BS-DEMO-VENTE-001** et **BS-DEMO-LOC-001**.
4. Dans **Ventes → Commandes → Commandes**, retrouver la commande avec la référence client `BIKESHOPPING-DEMO`. Ouvrir la livraison et vérifier le numéro **BS-DEMO-VENTE-001**. Ouvrir la facture et vérifier qu'elle est comptabilisée. Le paiement peut faire l'objet d'un test supplémentaire.

À expliquer à l'oral : la nomenclature décrit les quantités de composants. L'ordre de fabrication enregistre leur consommation. Les mouvements de stock tracent le passage d'un exemplaire précis entre emplacements. La facture validée enregistre les écritures correspondantes.

## Parcours de location au comptoir

Le scénario laisse une location terminée et une demande en brouillon du vélo **BS-DEMO-LOC-001**. Les comptes `bikeshopping-demo-vente` et `bikeshopping-demo-atelier` ont des droits distincts. L'administrateur peut leur attribuer des mots de passe locaux depuis **Paramètres → Utilisateurs et sociétés → Utilisateurs**.

Si le brouillon a déjà été traité, créer une nouvelle demande à une période libre pour **Client BikeShopping - Démo**, avec **Magasin Bruxelles - Démo** et le même numéro de série. Pour une répétition rapide, l'administrateur local peut jouer les deux rôles quand il possède les deux groupes.

Après une mise à niveau du module, actualiser l'onglet Odoo pour charger la nouvelle vue. Si l'ajout d'un contrôle ouvre une boîte de dialogue, cliquer sur **Enregistrer & Fermer**, puis sur **Enregistrer manuellement** dans la demande. Les contraintes métier s'appliquent lors de cet enregistrement.

| Acteur | Manipulation | Résultat |
| --- | --- | --- |
| Vendeur | **Location de vélos → Demandes de réservation**, ouvrir le brouillon, cliquer sur **Confirmer**. | État **Confirmée**. |
| Vendeur | Tenter **Remettre le vélo** avant le contrôle. | Odoo bloque la remise. |
| Mécanicien | Ouvrir la demande, onglet **États des lieux**, ajouter une ligne **Conforme** et enregistrer. | Type **Départ**. |
| Vendeur | Cliquer sur **Remettre le vélo** puis sur **Enregistrer le retour**. | État **En cours**, puis **À contrôler**. |
| Mécanicien | Dans **États des lieux**, ajouter un contrôle **Non conforme** et tenter **Valider le contrôle**. | La clôture est refusée. |
| Mécanicien | Enregistrer le contrôle, cliquer sur **Ouvrir l'intervention** sur sa ligne, puis traiter la demande corrective dans **Maintenance**. | L'intervention porte le numéro de série du vélo. Un clic ultérieur ouvre la même demande. |
| Mécanicien | Passer l'intervention à **Réparé**, puis revenir à la demande dans **Location de vélos → Demandes de réservation**. | Le vélo reste bloqué tant que le nouveau contrôle n'a pas été validé. |
| Mécanicien | Consigner un nouveau contrôle de retour **Conforme**, puis **Valider le contrôle**. | État **Terminée**, historique conservé. |

Une intervention en cours, archivée ou envoyée au rebut bloque un nouveau contrôle conforme. Chaque contrôle de retour non conforme a sa propre intervention. L'app **Maintenance** représente l'entretien du parc de location. **Réparations** reste disponible pour le SAV des vélos clients.

## Réseau de magasins, CRM et recrutement

Après le chargement du scénario de base, installer les applications complémentaires et charger le second jeu de données sur la base de test.

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i sale_crm,website_event,mass_mailing,hr_recruitment --without-demo=all --no-http --stop-after-init
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/load_operations_demo.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
docker compose restart odoo
~~~

Le script réutilise le magasin de Bruxelles et ajoute neuf magasins fictifs. Il affiche les références créées. Une nouvelle exécution reconnaît la commande `BIKESHOPPING-DEMO-RESEAU` et évite de dupliquer le scénario.

| Application | Vérification |
| --- | --- |
| **Achats et Inventaire** | Rechercher la commande fournisseur `BIKESHOPPING-DEMO-RESEAU`, puis les mouvements du produit `BS-DEMO-RESEAU-KIT`. Les 24 kits reçus à la centrale alimentent les dix magasins à raison de deux kits chacun, via les règles min/max et les routes de réapprovisionnement. |
| **CRM et Ventes** | Ouvrir l'opportunité **BikeShopping - Demande d'essai (démo)** et retrouver son activité de relance et le devis référencé `BIKESHOPPING-DEMO-CRM`. |
| **Événements et E-mail Marketing** | Ouvrir **BikeShopping - Essai de vélos (démo)** pour voir l'inscription et les places disponibles. La campagne **BikeShopping - Suivi après l'essai (démo)** est en brouillon et cible ce participant fictif. |
| **Recrutement** | Ouvrir **Technicien bicyclettes - Démo** et suivre la candidature fictive jusqu'à **Candidature retenue**. Le compte RH fictif peut gérer la candidature. Les comptes vendeur et mécanicien n'y ont pas accès. |
| **Facturation** | Ouvrir la facture comptabilisée de `BIKESHOPPING-DEMO`. Vérifier le journal des ventes, le numéro du vélo sur la livraison et les lignes équilibrées du compte client, du produit et de la TVA. |

## Tests automatisés

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -u bike_retail_rental --test-tags /bike_retail_rental --http-port=8075 --http-interface=127.0.0.1 --stop-after-init
~~~

Le port interne 8075 permet d'exécuter les tests pendant que l'instance normale écoute sur 8069. Le rapport Odoo couvre les droits, les créneaux, les actions visibles, les états des lieux et le blocage pendant une intervention.

Le test de concurrence utilise deux transactions PostgreSQL sur le vélo de démo. Il vérifie l'attente de la seconde confirmation, la reprise après abandon et le rejet d'une transaction qui travaille sur une version devenue obsolète. Les réservations créées par le test sont annulées par retour arrière de la transaction.

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/check_rental_concurrency.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=critical
~~~

# Scénario de démonstration BikeShopping

## Préparation de la base locale

Sur une base de test de BikeShopping créée sans données de démonstration, utiliser le `README-Docker.md` pour démarrer la pile. Exécuter les commandes suivantes dans PowerShell depuis le dossier contenant `compose.yaml`.

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i bike_retail_base,bike_retail_rental,purchase_stock,mrp,repair,maintenance --without-demo=all --no-http --stop-after-init
docker compose restart odoo
~~~

Sur une base déjà créée après un changement de branche ou une fusion, mettre à niveau les modules avant de lancer les scénarios :

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -u bike_retail_base,bike_retail_rental --no-http --stop-after-init
docker compose restart odoo
~~~

Charger l'exemple fictif avec l'ORM Odoo. Le script s'arrête si la commande identifiée par la référence `BIKESHOPPING-DEMO` existe déjà.

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/load_demo.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
~~~

Le script confirme et enregistre des opérations, y compris une facture client. L'exécuter sur une base de test. Les références des documents sont affichées à la fin.

## Catalogue fictif pour les démonstrations

Après avoir chargé le scénario ci-dessus, enrichir la même base de test :

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/load_catalog.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
~~~

Le catalogue ajoute 16 modèles de vélos urbains, VTT, de route et électriques, ainsi que 12 accessoires et 12 pièces détachées. Chaque modèle possède un exemplaire de vente et un exemplaire de location, chacun identifié par un numéro de série. Les vélos sont placés dans le magasin fictif `BDEMO` ; les accessoires et pièces sont répartis entre ce magasin et la centrale. Les vélos de location ont des tarifs fictifs à la journée, à la semaine et pour 30 jours.

Les prix, coûts et quantités sont des exemples, pas des données du client. Le stock initial est enregistré par inventaire ; il ne représente pas des achats. Les articles portent la référence `BS-MOCK-` et le suffixe « Démo ». Une relance ne remet pas les quantités à leur valeur initiale et ne modifie pas les articles déjà chargés. Si une référence existe déjà sans appartenir au jeu de données, l'import s'arrête pour éviter d'écraser des données.

Dans **Inventaire → Produits**, rechercher `BS-MOCK` pour consulter les articles, puis ouvrir leurs quantités et numéros de série. Dans **Location de vélos**, créer une demande en choisissant le magasin fictif et un numéro contenant `-LOC-`. Ce catalogue ne crée ni achats, ni factures, ni réservations supplémentaires.

Si le catalogue a été chargé avant l'ajout des tarifs semaine/mois, exécuter une fois la commande suivante. Elle ne modifie que les vélos fictifs dont les deux tarifs sont encore à zéro :

~~~powershell
Get-Content -LiteralPath 'scripts/load_demo_rental_rates.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
~~~

Exemple : `BS-MOCK-CITY-01-LOC-001` vaut 18 € par jour, 90 € pour sept jours et 270 € pour 30 jours. Chaque période commencée de 24 heures compte pour un jour ; pour une durée mixte, le système utilise la combinaison la moins chère couvrant la durée. Un tarif semaine ou 30 jours à zéro désactive ce forfait. À la confirmation, les tarifs sont conservés sur la réservation ; une mise à niveau fige les tarifs actuels des anciennes réservations non brouillon. Ces règles et montants sont des hypothèses de démonstration à valider avec le client. La caution et la facturation restent à réaliser.

## Réseau de magasins et scénarios commerciaux fictifs

Après avoir chargé le scénario et le catalogue, installer les applications natives utilisées par ces exemples :

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i crm,event,hr_recruitment,website_sale,website_sale_stock,website_sale_collect,delivery --no-http --stop-after-init
docker compose restart odoo
~~~

Puis charger les exemples, dans cet ordre :

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/load_demo_stores.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
Get-Content -LiteralPath 'scripts/load_demo_business.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
Get-Content -LiteralPath 'scripts/load_demo_website.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
~~~

- **Magasins :** dix entrepôts de magasin et dix caisses fictives avec leurs journaux, tous liés à la centrale comme source de réapprovisionnement. Le script retrouve les magasins des deux jeux de données au lieu d'en créer d'autres. Une vente avec clôture de caisse reste à tester.
- **CRM, événements, recrutement :** trois opportunités et un devis en brouillon lié, deux événements et quatre inscriptions, deux postes et quatre candidatures. Les exemples n'ont pas d'adresses e-mail ni de relances automatiques ; leur chargement ne contacte personne.
- **Boutique locale :** 22 accessoires et pièces sont publiés à l'adresse `/shop`, avec le stock de Bruxelles, une livraison fictive à 8 € et un retrait à 0 €. La configuration modifie l'entrepôt du site de la société de test. D'autres modes de livraison natifs peuvent aussi être présents ; il reste à les revoir avant démonstration. Les vélos ne sont pas publiés : le stock web doit encore distinguer les exemplaires à vendre de ceux à louer. Le paiement et les commandes web complètes restent à tester.

Les scripts réutilisent leurs identifiants externes et ne dupliquent pas les exemples à la relance. La configuration initiale du site n'est pas réappliquée après une première exécution afin de préserver les modifications ultérieures.

## Vélos de seconde main

Sur le numéro de série d'un vélo, cocher **Second-hand bicycle**, choisir son état et ajouter si nécessaire des notes et documents. Ces informations sont propres à l'exemplaire, même lorsque plusieurs vélos partagent le même produit. Les attributs de taille et les filtres restent à configurer et tester.

## Statut VIP

Installer le module sur la base de test :

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i bike_retail_vip --no-http --stop-after-init
docker compose restart odoo
~~~

La fiche contact affiche le statut VIP. Le seuil est paramétrable sur la fiche société, avec 3 000 € par défaut. L'hypothèse actuelle additionne, pour la société courante et le partenaire commercial, les factures client comptabilisées TTC et soustrait les avoirs ; elle ne tient pas compte du statut de paiement. Le seuil est strict : exactement 3 000 € ne suffit pas. Le total est visible par les utilisateurs comptables. Cette assiette est à valider avec le client. **La remise de 1 % n'est pas encore appliquée automatiquement**, ni en vente ni en caisse ou sur le web.

~~~powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -u bike_retail_vip --test-tags /bike_retail_vip --http-port=8075 --http-interface=127.0.0.1 --stop-after-init
~~~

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

Le script réutilise les dix magasins de `load_demo_stores.py`, ou les crée s'ils n'existent pas encore. Il reconnaît aussi les anciens codes `BDS02` à `BDS10`. Si les deux versions d'un même magasin existent déjà, il s'arrête pour éviter d'en choisir ou supprimer une arbitrairement. Une nouvelle exécution reconnaît la commande `BIKESHOPPING-DEMO-RESEAU` et évite de dupliquer le scénario.

Sur la base de test locale, les deux scripts ont été exécutés puis relancés : une centrale et dix magasins sont présents, avec une commande réseau, onze règles de réapprovisionnement, deux kits par magasin et quatre kits restants à la centrale. La référence de la commande observée est `P00003` ; elle peut être différente sur une autre base.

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

Il couvre également la livraison d'un vélo de vente, le refus de livraison d'un vélo de location sur une commande de vente, son transfert interne et le refus de changer l'affectation d'un vélo lié à une location active. Le contrôle à la livraison ne bloque pas nécessairement la commande ou l'encaissement en caisse : Odoo peut laisser une livraison de caisse en attente après une erreur de stock. Il faut encore contrôler la caisse avant paiement et tester le site. Les changements d'affectation concurrents restent à sécuriser.

Le test de concurrence utilise deux transactions PostgreSQL sur le vélo de démo. Il vérifie l'attente de la seconde confirmation, la reprise après abandon et le rejet d'une transaction qui travaille sur une version devenue obsolète. Il teste aussi réservation puis changement d'affectation, et l'ordre inverse. Les réservations et changements d'affectation du test sont annulés par retour arrière. Ce contrôle ne simule pas encore deux requêtes HTTP complètes avec reprise automatique après une confirmation concurrente validée.

~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/check_rental_concurrency.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=critical
~~~

## Facture de location et caution prévisionnelle

Après mise à niveau de `bike_retail_rental`, créer un produit **service vendable** de test et régler les taxes de test appropriées. Dans une demande de location, renseigner le service à utiliser pour la facturation et, si souhaité, le montant de caution prévisionnel. Confirmer la demande. Un utilisateur ayant accès à la location et aux factures peut choisir **Prepare draft invoice** ; la facture client est créée en brouillon et reste liée à la location. Le service peut être choisi après confirmation tant qu'aucune facture non annulée n'existe.

Le montant calculé de la location est transmis comme prix unitaire de la ligne ; Odoo applique les taxes configurées sur le produit et la facture. Une deuxième facture non annulée est refusée ; après annulation d'une facture, un nouveau brouillon peut être créé. Aucune facture n'est automatiquement comptabilisée ni payée.

**La caution est uniquement un montant prévu** : elle ne crée ni paiement, ni écriture, ni remboursement. Le traitement comptable de la caution, la facturation des dégâts, la fiscalité et les modalités de règlement restent à valider avec le client. Voir [règles et questions financières](location-finance.md).

# Location web et parcours financier de test

## Installation dans une base de test

Depuis le dossier contenant `compose.yaml`, avec Docker et la base de démonstration démarrés :

```powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -i bike_retail_rental_web -u bike_retail_rental --without-demo=all --no-http --stop-after-init
docker compose restart odoo
```

Le module dépend du module de location, du site Web et du portail Odoo. Pour les données fictives, charger au préalable les scénarios et le catalogue existants. Sur une base de test déjà équipée du magasin `BDEMO`, du catalogue et du vendeur fictif, cette commande active uniquement ces éléments pour la location web :

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/location-web-setup-demo.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=error
```

Le script n'écrase pas un autre compte de service déjà configuré. En dehors de la démo, un administrateur choisit sur la fiche société un compte interne dédié avec le rôle **Bike Retail / Salesperson** et l'accès à la société, puis active **Allow online bicycle rental pickup** sur chaque magasin autorisé. Aucun magasin n'est activé par défaut. La démo réutilise le compte vendeur fictif existant ; un compte technique dédié à droits limités est préférable pour une utilisation réelle.

## Réserver un vélo

1. Se connecter avec un compte client Odoo. Ouvrir **Louer un vélo** ou `/location/velos`.
2. Choisir un magasin activé, une date et une heure de départ et de retour, puis rechercher. Le fuseau affiché est celui du compte, sinon celui de la société, sinon UTC. Les heures ambiguës ou inexistantes lors d'un changement d'heure sont refusées.
3. Choisir un vélo identifié par son numéro de série et confirmer. Le client est celui du compte connecté ; il ne peut pas être choisi dans le formulaire.
4. Consulter **Mes réservations**. Chaque compte ne voit que ses propres réservations web, même si plusieurs comptes sont rattachés au même contact. Les réservations saisies uniquement au comptoir ne sont pas listées dans cet espace.

La recherche utilise les mêmes vérifications de dates, d'affectation, de stock et de disponibilité que la réservation au comptoir. La confirmation réexécute les contrôles et prend le même verrou sur le vélo : une recherche ne garantit donc pas que le vélo sera encore libre au moment du clic. Le montant indiqué avant confirmation est indicatif ; les tarifs sont figés lors de la confirmation. Seuls les vélos de location avec un tarif journalier strictement positif sont proposés en ligne. Les locations web sont limitées à 366 jours. La liste du client affiche au plus 50 réservations.

Le parcours ne crée pas de paiement, ne valide pas de facture et ne collecte pas de caution. L'annulation par le client depuis le site et les notifications ne sont pas implémentées. Le calcul du tarif (notamment mois de 30 jours et taxes) reste à valider avec le client.

## Caution et dégâts

Le comptable enregistre les éventuels paiements Odoo séparément, puis peut les lier à la location comme preuves de versement ou de restitution. Une écriture comptabilisée ne garantit pas à elle seule le rapprochement bancaire. Un état des lieux de retour non conforme peut donner lieu à une facture de dégâts **en brouillon**, avec montant et service saisis manuellement. Le module ne déduit pas la caution de cette facture.

Les règles détaillées, les droits et les questions ouvertes sont dans [location-finance.md](location-finance.md). Aucune opération réelle ne doit être réalisée avec les données fictives.

## Vérifications reproductibles

```powershell
docker compose exec -T odoo /entrypoint.sh odoo -d bikeshopping_db -u bike_retail_rental,bike_retail_rental_web --test-tags /bike_retail_rental,/bike_retail_rental_web --http-port=8075 --http-interface=127.0.0.1 --stop-after-init
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath 'scripts/location-web-concurrency.py' -Raw -Encoding UTF8 | docker compose exec -T odoo /entrypoint.sh odoo shell -d bikeshopping_db --no-http --log-level=critical
```

Les tests comprennent notamment le formulaire HTTP avec protection CSRF, l'isolation de deux comptes, le refus de réserver un vélo déjà pris au comptoir, le parcours réservation → départ → retour → facture brouillon, ainsi qu'un retour endommagé avec paiements fictifs liés et facture de dégâts brouillon. Le contrôle de concurrence utilise le compte interne fictif comme demandeur web et deux transactions annulées : il vérifie le verrou dans les deux sens et une version obsolète, mais ne remplace pas un test de deux navigateurs avec une confirmation concurrente effectivement validée et reprise HTTP.

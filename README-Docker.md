# BikeShopping — Installation et travail en équipe

Le projet utilise **Odoo 18 Community** et **PostgreSQL 16**. Chaque membre lance Odoo sur son PC et crée sa propre base `bikeshopping_db`. GitHub partage le code, la configuration Docker et les données de test versionnées.

## 1. Prérequis

- Git
- Docker Engine sur Linux ou Docker Desktop sur macOS et Windows
- Le plugin Docker Compose, accessible avec `docker compose version`

Démarrer Docker avant de lancer le projet.

## 2. Cloner le dépôt et configurer `.env`

Une fois la configuration Docker fusionnée dans `main`, cloner le dépôt.

```bash
git clone https://github.com/Costawaldyr/HELB-bike-retail-erp-odoo.git
cd HELB-bike-retail-erp-odoo
```

Si le dépôt est déjà cloné, ouvrir un terminal dans le dossier contenant `compose.yaml`.

Créer `.env` à partir de `.env.example`.

```bash
cp -n .env.example .env
```

Sous PowerShell, si `.env` n’existe pas encore, utiliser `Copy-Item .env.example .env`.

Dans `.env`, remplacer `change-me` par le mot de passe PostgreSQL local et vérifier les valeurs `ODOO_VERSION=18.0`, `POSTGRES_VERSION=16` et `POSTGRES_VOLUME=bikeshopping_db`. Chaque membre peut choisir son propre mot de passe. Le fichier `.env.example` est versionné et le fichier `.env` est ignoré par Git.

## 3. Démarrer Odoo

```bash
docker compose config --quiet
docker compose up -d
docker compose ps
```

Le service `db` doit afficher **healthy** et le service `odoo` **Up**.

Sur Linux, si Docker affiche `permission denied` pour `/var/run/docker.sock`, utiliser `sudo docker compose up -d` et `sudo docker compose ps`. Si ton utilisateur vient d’être ajouté au groupe `docker`, ouvre une nouvelle session avant de réessayer sans `sudo`.

## 4. Créer la base locale

Ouvrir le [gestionnaire de bases Odoo](http://127.0.0.1:8069/web/database/manager). Si Docker tourne dans une VM, ouvrir le lien dans le navigateur de cette VM. Si `ODOO_PORT` a été modifié dans `.env`, utiliser ce port dans l’adresse.

1. Cliquer sur **Create Database**.
2. Saisir `bikeshopping_db` comme nom de base.
3. Utiliser le mot de passe maître demandé par le gestionnaire et le conserver pour les futures sauvegardes ou restaurations.
4. Choisir un email et un mot de passe pour le compte administrateur Odoo.
5. Sélectionner la Belgique et le français. Désactiver les données de démonstration Odoo pour démarrer avec une base propre.

Le mot de passe PostgreSQL dans `.env` sert à la connexion entre les conteneurs. Le compte administrateur Odoo et le gestionnaire de bases ont chacun leur propre mot de passe.

## 5. Installer le module `bike_retail_base`

Compose monte le dossier `custom_addons/` dans Odoo. Lorsque le module est disponible sur ta branche, suis ces étapes.

1. Activer le mode développeur dans les paramètres Odoo.
2. Ouvrir **Applications → Mettre à jour la liste des applications**.
3. Chercher `bike_retail_base`. Si nécessaire, retirer le filtre **Applications** de la barre de recherche.
4. Installer le module.

Après une modification Python, redémarrer Odoo avec `docker compose restart odoo`. Si la modification touche les champs, les vues XML, les droits ou les données déclarées dans le manifeste, mettre aussi le module à niveau depuis **Applications**.

## 6. Travailler à quatre avec GitHub

Pour chaque tâche, partir de `main` à jour et créer une branche dédiée.

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/vel-03-rental-booking
```

Une fois les changements testés et commités, publier la branche.

```bash
git push -u origin feat/vel-03-rental-booking
```

Ouvrir une Pull Request vers `main` avec les étapes de test pour la personne qui relit.

Les quatre bases peuvent s’appeler `bikeshopping_db` parce qu’elles tournent sur des PC différents. Un vélo, une commande ou un magasin ajouté dans l’interface Odoo reste dans la base locale. Pour que toute l’équipe retrouve les mêmes données de test, ajouter un jeu de données fictives en XML ou CSV au dépôt et documenter son chargement.

Pour une démonstration commune, désigner une instance de test. Y récupérer `main`, mettre à niveau les modules concernés et rejouer le scénario de démo.

Garder le fichier `.env`, les sauvegardes et les pièces jointes hors de GitHub. La sauvegarde Velor existante provient d’Odoo 19. Pour récupérer ses données dans Odoo 18, partir d’une base propre et importer les données utiles depuis des exports compatibles.

## 7. Commandes utiles

| Besoin | Commande |
| --- | --- |
| Vérifier les conteneurs | `docker compose ps` |
| Lire les derniers logs Odoo | `docker compose logs --tail=80 odoo` |
| Redémarrer Odoo | `docker compose restart odoo` |
| Arrêter les services | `docker compose stop` |
| Reprendre le travail | `docker compose up -d` |

Le volume `bikeshopping_db` conserve les données PostgreSQL. Le volume `bikeshopping_odoo` conserve notamment les pièces jointes Odoo. **`docker compose down -v` supprime ces volumes et leurs données locales.**
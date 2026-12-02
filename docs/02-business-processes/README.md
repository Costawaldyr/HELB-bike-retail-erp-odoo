# Flux métier BikeShopping

## Approvisionnement, montage et distribution

Les dix magasins appartiennent à une seule société. L'entrepôt central réceptionne les achats, alimente l'atelier et approvisionne les magasins. Chaque vélo possède un numéro de série.

~~~mermaid
flowchart LR
    A["Magasin ou règle de stock demande un réapprovisionnement"] --> B["Centrale valide la commande fournisseur"]
    B --> C["Centrale réceptionne les produits"]
    C --> D{"Composants à assembler ?"}
    D -->|Oui| E["Atelier assemble le vélo et affecte le numéro de série"]
    D -->|Non| F["Centrale réceptionne le vélo complet avec son numéro"]
    E --> G["Centrale transfère le stock au magasin"]
    F --> G
    G --> H["Magasin valide la réception"]
    H --> I["Stock consultable au global et par emplacement"]
~~~

Un écart à la réception donne lieu à un reliquat ou à une correction documentée. Le transfert entre magasins reprend le numéro de série existant. L'approvisionnement de vélos complets reste à confirmer avec le client.

## Vente et comptabilisation

| Canal | Flux attendu | Points de contrôle |
| --- | --- | --- |
| Magasin | Ouvrir la caisse, sélectionner l'article et le numéro vendable, encaisser, clôturer la session. | Prix TTC, bon stock et écriture de caisse. |
| Web | Consulter le catalogue, choisir les articles et accessoires, sélectionner livraison ou retrait et commander. | Frais, disponibilité et magasin de retrait. |
| B2B | Préparer le devis, appliquer les tarifs et la position fiscale, confirmer, livrer et facturer. | Prix HT, taxes et stock professionnel. Pour le leasing, échéances et traitement de l'option d'achat. |
| Comptabilité | Valider les factures, contrôler les journaux et enregistrer le règlement. | Montant, taxes et référence au document d'origine. |

Le numéro doit être autorisé à la vente. Les retours restent liés au document d'origine. Le statut VIP s'applique selon le cumul d'achats et l'assiette convenue.

## Location et remise en circulation

~~~mermaid
flowchart TD
    A["Client demande une location au comptoir ou en ligne"] --> B["Vendeur choisit le magasin, la période et le numéro"]
    B --> C{"Vélo disponible sur le créneau ?"}
    C -->|Non| D["Proposer un autre créneau ou un autre vélo"]
    C -->|Oui| E["Vendeur confirme"]
    E --> F["Mécanicien enregistre l'état des lieux de départ"]
    F --> G{"Contrôle conforme ?"}
    G -->|Non| H["Atelier traite l'écart puis recontrôle"]
    H --> F
    G -->|Oui| I["Vendeur remet le vélo et consigne la caution"]
    I --> J["Vendeur enregistre le retour"]
    J --> K["Mécanicien enregistre l'état des lieux de retour"]
    K --> L{"Contrôle conforme ?"}
    L -->|Non| M["Vélo indisponible, intervention et facture d'éventuels dégâts"]
    M --> K
    L -->|Oui| N["Mécanicien valide et clôture le contrôle"]
    N --> O["Vélo remis en circulation et caution traitée"]
~~~

Dans le module actuel, la confirmation et la remise vérifient le magasin, le numéro et les réservations existantes. Un contrôle conforme de départ autorise la remise. Un retour non conforme donne accès à une intervention corrective dans Maintenance. Le vélo reste à contrôler pendant l'intervention et jusqu'à la validation d'un nouveau contrôle conforme. Les tarifs, la caution, la facturation de location et la réservation web restent des écarts.

## SAV, relation client et recrutement

| Domaine | Flux attendu | Validation |
| --- | --- | --- |
| SAV | Identifier le vélo, créer une demande de réparation et transmettre à l'atelier. Enregistrer l'intervention, les pièces, puis la restitution. | Historique du numéro et enquête à la clôture. |
| CRM | Saisir une piste, la qualifier, planifier une relance et créer un devis si elle se concrétise. | Attribution au bon vendeur et droits sur les données client. |
| Événements | Publier un événement, suivre les inscriptions, puis exploiter la liste des participants. | Relances ciblées et statistiques. |
| Recrutement | Créer un poste, enregistrer les candidatures, les faire avancer et enregistrer la décision. | Vérifier les accès RH et direction. |

Les tests de droits doivent inclure le vendeur, le mécanicien, le comptable, les RH et la direction, avec les groupes natifs qui correspondent à leurs tâches.

# Architecture métier BikeShopping

Une société exploite les dix magasins et la centrale. La centrale réceptionne les achats, l'atelier transforme les composants, puis le magasin reçoit chaque vélo avec son numéro de série. Les caisses, devis et commandes du site alimentent la facturation. La location réutilise le client, le magasin et le numéro de série.

~~~mermaid
flowchart LR
    P["Fournisseurs"] --> A["Achats"]
    A --> I["Inventaire central et magasins"]
    I <--> M["Fabrication et réparations"]
    I --> S["Caisse, Ventes B2B et boutique"]
    I --> R["Location et états des lieux"]
    C["Contacts, CRM et événements"] --> S
    C --> R
    S --> F["Facturation et comptabilité"]
    R -. "Intégration à développer" .-> F
    RH["Recrutement"] --> U["Utilisateurs et groupes"]
    U --> S
    U --> R
~~~

| Information métier | Modèle Odoo retenu |
| --- | --- |
| Société et magasin | `res.company`, `stock.warehouse` |
| Modèle de vélo et exemplaire | `product.product`, `stock.lot` |
| Quantité et mouvements | `stock.quant`, `stock.picking` et `stock.move` |
| Assemblage | `mrp.bom` et `mrp.production` |
| Client, vente et facture | `res.partner`, `sale.order` et `account.move` |
| Demande de location, contrôle et intervention atelier | `bike.rental`, `bike.rental.inspection` et `maintenance.request` |

Voir les [processus](02-business-processes/README.md) et l'[analyse de couverture](03-gap-analysis/README.md) pour les configurations et développements à valider.

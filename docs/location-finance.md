# Location : facturation et caution

## Ce que fait le prototype

- Les tarifs par jour, semaine et période de 30 jours et le montant de location sont calculés dans la demande ; les tarifs sont figés à la confirmation.
- Le vendeur peut saisir un **montant de caution prévisionnel**, sans opération de paiement ou de comptabilité automatique.
- Sur une location confirmée, en cours, à contrôler ou terminée, un utilisateur autorisé sur la location et sur la facturation peut préparer une **facture client en brouillon**. Le produit doit être un service vendable de la même société ou sans société.
- La facture reprend le client, la référence et le montant de location comme prix unitaire. Les taxes proviennent des réglages Odoo du produit et de la facture ; il faut vérifier le montant final avant toute validation.
- Une seule facture client non annulée peut être liée à une location. Un brouillon ou une facture annulée permet d'en préparer une nouvelle ; la facture initiale reste dans l'historique.
- Le système ne comptabilise ni n'encaisse automatiquement la facture et n'ajoute pas la caution à celle-ci.
- L'annulation d'une location ne modifie pas automatiquement une facture déjà préparée ou comptabilisée ; le traitement de l'annulation doit être défini et effectué séparément.
- Un utilisateur autorisé en facturation peut lier manuellement à la location des paiements client Odoo existants, entrants ou sortants, ayant une écriture comptabilisée. Le client, la société et la devise doivent correspondre ; un paiement déjà affecté à une facture n'est pas accepté. Chaque paiement ne peut être lié qu'à une seule location. Un paiement en brouillon ne peut pas servir de justificatif.
- Les totaux affichés additionnent les paiements entrants et sortants valides. Une restitution liée ne peut pas dépasser les versements liés. Si un paiement est ensuite annulé, affecté à une facture ou ne remplit plus les critères ci-dessus, le dossier est signalé **à vérifier** et ce paiement n'est plus compté comme justificatif valide. Un lien créé n'est pas modifiable ou supprimable par le profil de facturation : cette limite de correction doit être définie avec le responsable comptable.
- Un paiement lié et une écriture comptabilisée ne prouvent pas à eux seuls un rapprochement bancaire ou une remise effective d'espèces. L'utilisateur comptable vérifie les pièces et le statut du paiement.
- Après un contrôle de retour non conforme, un utilisateur autorisé peut préparer une **facture de dégâts distincte en brouillon**, liée au contrôle, avec un service et un montant saisis manuellement. Un contrôle ne peut avoir qu'une facture de dégâts non annulée ; la facture de location reste distincte. Aucune déduction automatique de la caution n'est effectuée.

Ces éléments ont été vérifiés par des tests Odoo sur une base fictive. Ils constituent un socle de démonstration et non une validation de la procédure financière du client.

## Questions à valider avant d'aller plus loin

1. La caution est-elle encaissée ou seulement préautorisée ? Quel montant selon le vélo et la durée ?
2. À quel moment restituer la caution et comment traiter une restitution partielle ?
3. En cas de dégâts, faut-il une facture distincte, une retenue sur la caution ou les deux ? Qui approuve le montant ?
4. Les tarifs annoncés sont-ils TTC ou HT ? Quelles taxes, quels journaux et quels modes de paiement utiliser ?
5. Quand facturer : à la confirmation, au départ, au retour ou selon un autre événement ? Comment traiter annulation et remboursement ?
6. La période « mois » vaut-elle 30 jours ou un mois calendaire ? Quelles règles de retard et de prolongation appliquer ?

Le module ne crée aucun paiement de caution et n'exécute aucun remboursement : il ne fait que lier des paiements Odoo déjà enregistrés. La retenue automatique sur caution, le rapprochement bancaire, la validation des montants de dégâts et les écritures spécifiques à la caution restent à définir et vérifier avec le client.

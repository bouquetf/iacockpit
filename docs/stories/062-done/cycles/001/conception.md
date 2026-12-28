# Conception de la story #062

Ajouter à ProjectDetail une vue projet puis story en lecture seule. La passerelle contrôle les droits à chaque lecture et assemble des instantanés depuis les plans, reçus, audits et événements Git/CI autorisés. Garder une référence initiale datée immuable. Identifier ajouts, reports, retraits, jalons, dépendances, progression et inconnues sans prévoir de délai. Séparer fin de tâche, verdict et intégration.
Préférer une interrogation toutes les 5 s à un flux persistant. En local sain viser au plus 6 s de la disponibilité de la preuve à son affichage. Signaler le retard après 15 s sans synchronisation. Conserver le dernier état daté après coupure, purger sur révocation. Resynchroniser intégralement, dédupliquer par source et identifiant, rejeter les événements antérieurs. Seuls les liens autorisés, non expirés du bon projet, SHA et tentative sont actifs. Retour par retrait de la vue sans altérer la référence.

Voir les [critères](../../story.md) et les [contrôles](qualite.md).

# Contrôles de #066

Cadrage r et s, [registre](../../preparation/missions.json). Chaque ligne est obligatoire et demande une assertion Python locale.

| Critère | Nominal | Limite et preuve |
| --- | --- | --- |
| C1 | Inventaire par risque | Inconnu → couverture complète, prérequis absent visible |
| C2 | Suivi indépendant | Changement mixte, dépendance ou clé incertaine → invalidation |
| C3 | Relecture puis intégration puis finale | Deux demandeurs, correction, preuve incomplète → aucune fausse réussite |
| C4 | Nouvelle preuve exploitable | Cause renumérotée sans progrès → pause motivée |
| C5 | Comparatif à périmètre fixe | Chevauchement et valeur absente préservés |
| C6 | Commandes de préparation, tâche et reprise | Aucun GO, une seule écriture par espace |

Python 3.13.7 standard. Tests ciblés puis découverte tools, story-loop et story-docs, workflow et git diff --check requis. Aucun contrat applicatif, UI, migration, dépendance, JVM ou pile CI modifié. Pas de service partagé. Qualification de livraison distincte.

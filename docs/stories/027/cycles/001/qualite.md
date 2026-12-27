# Contrôles de #027

Les sept lignes suivent la [story](story.md). Une preuve obligatoire absente bloque la décision.

| ID | Nominal | Refus à reproduire | Preuve obligatoire |
|---|---|---|---|
| C1 | Tentative, build, pipeline et SHA concordants | Autre build vert | Archive et verdict terminal |
| C2 | Source seule ou combinaison avec cible figée | Conflit ou régression combinée | Dépôt jetable et parents |
| C3 | Parcours sur le paquet isolé | Seuil dépassé ou inspection absente | Playwright, axe et mesures |
| C4 | Critère, commande, résultat, versions, durée et empreinte liés | Rapport remplacé | Relecture hors ligne |
| C5 | Consultation après échec puis correction | Secret fictif ou exemption injustifiée | Sortie CLI à 80 et 120 colonnes |
| C6 | Frontières et inspections conformes | Cycle, accès direct ou preuve obsolète | verifyModules, GatewayBoundaryTest et inspection |
| C7 | regressions-v1 sur le parent cible | Nouvelle alerte sans hook | Comparaison complète sans SonarQube |

Python 3.13 et bibliothèque standard pour les tests CI à chaque incrément. Conserver les six étapes de #026, JDK 25, Gradle 9.9.4, PostgreSQL jetable, Checkstyle, npm ci du verrou web, TypeScript, ESLint, Vitest et contrat OpenAPI. Vérifier la couverture des diagnostics selon #056, sans inventer de taux de lignes. Les outils navigateur verrouillés doivent rester isolés du poste. Aucun changement de contrat REST ou migration métier prévu. Revoir la migration SQLite du registre si la clé change. Inspections et tests réels obligatoires avant GO.

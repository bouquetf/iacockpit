# Relevé partiel du 29 décembre 2026

Depuis le poste local, consultation des noms, états et ports avec docker ps -a, des réseaux avec docker network ls et des noms de volumes avec docker volume ls. Les ressources ci-dessous sont regroupées par nom, sans décision de propriété.

| Groupe observé | Port local du contrôleur | Agents actifs | Réseaux | Volumes | Décision |
|---|---|---|---|---|---|
| iacockpit-ci | 18080 | 2 | 3 | 7 | Conserver, cible présumée à confirmer |
| closure026 | 18126 | 2 | 3 | 9 | Conserver, qualification à identifier |
| ci025-e502… | 58474 | 2 | 3 | 9 | Conserver, qualification à identifier |
| ci025-83e5… | aucun observé | 0 observé | 0 observé | 9 | Examiner la provenance et les preuves, conserver |

Les trois contrôleurs sont actifs et exposés sur 127.0.0.1. La consultation anonyme de /api/json retourne HTTP 403 pour chacun. Aucun identifiant consulté. Le nombre d’exécuteurs, les observateurs, les scripts chargés, les files et les builds restent à vérifier avec un accès autorisé. Ce relevé ne prouve ni l’inactivité ni la restaurabilité. Aucun changement de pile, aucune suppression.
Vérification après reprise a2 par ci.migration.resources() en lecture seule. Les quatre groupes ci-dessus donnent les mêmes décomptes. iacockpit-ci est classé keep, les trois autres groupes review. Cette comparaison limitée exclut les piles de tests jetables du cycle.
Après les régressions, les trois contrôleurs et leurs six agents sont en marche. Les quatre groupes ont les mêmes effectifs de conteneurs, volumes et réseaux. Aucun nom de conteneur, réseau, volume ni dépôt d’image ne correspond aux treize identifiants de piles jetables des rapports tmp/071-regression.log et tmp/cluster071*.log. Cette comparaison ne vérifie pas les historiques ni les données privées.

# Contrôle B03 du 23 décembre 2026

Sur la même machine que les deux worktrees, d3 et d4 ont vérifié indépendamment les exports Inspect Code transmis et les empreintes. L’utilisateur confirme la fin de l’indexation et le même périmètre pour la nouvelle analyse du seul candidat après correction. Racines Git .worktrees/056-reference (524a1db) et .worktrees/056 (ada2f08 avec correction de tools/test_diagnostics.py). Les deux racines ont été vérifiées avant remise et à réception. Aucun autre changement de source. Projet complet avec .agents et tools inclus, attesté par les résultats sur cycle.py et test_cycle.py et les deux diagnostics antérieurs dans tools/test_diagnostics.py. Les fichiers sans alerte ne sont pas explicitement énumérés par le format XML. Aucune affirmation d’un manifeste natif distinct.

## Métadonnées vérifiées

- Deux catalogues Project Default avec les mêmes 2 706 entrées par règle, langage, plugin, version, gravité et activation, PythonCore 263.9005.84. Profils sur disque identiques (SHA-256 9F46404A58E423B237763959778517D40C281972308B2958A03ECAB8769BADBC), ajout local commun de la règle ESLint, non livré. Les deux .idea/misc.xml indiquent temurin-25 et JDK_25, inchangés depuis 19 h 04 au plus tard. Le SDK est attesté par les fichiers projet, pas directement par les XML.
- 28 XML par export, tous lisibles. Empreinte SHA-256 de la concaténation triée par nom des noms UTF-8 suivis de NUL et du condensat binaire SHA-256 du fichier. Référence 20 h 06, 04d938292c846f49a62c62f4d86c94e674517c5ee9c7b0830b8e3caeaa865b65. Candidat final 21 h 16, 42697b73b286930bd7cbd41ebb54e40b76241cb7c06cd29723e92b7314000544. Les exports complets restent locaux dans tmp/inspection-056 du dépôt principal.
- Référence Git inchangée, sources du cycle écrites à 19 h 02, SHA-256 locaux F10DD9B6931146210B876AA78D3075F1EA145ABC8EF4730F51A7DB841725CA2F et 723D33DD6B8ED93A36D41E44292A02E6E1535CCE1254C588EAAB4DEF6DDF4D5A. Les deux nouveaux fichiers n’existaient pas en référence. Rapprochement par Git, dates et contrôle du contenu, sans double relevé natif de l’IDE.

## Manifeste du candidat

Les quatre empreintes relevées après inspection sont identiques à celles relevées avant inspection dans le [reçu 002/004](../002/task-004.md) et le [reçu 003/001](task-001.md). Dernière écriture de source à 20 h 10. Les trois colonnes de contrôle strict sont comptées dans les XML du candidat.

| Fichier | SHA-256 avant et après | Erreurs | Avertissements | Faibles |
| --- | --- | --- | --- | --- |
| tools/diagnostics.py | BAD676CDF2674364E2B850C015F0B4C11FB1897728798293F8F8CEC052EDB846 | 0 | 0 | 0 |
| tools/test_diagnostics.py | E364FDE2EE0176378E489B4DD27C49A41F26D8D489857115D81FB7E0CD05DC92 | 0 | 0 | 0 |
| .agents/skills/story-loop-fr/scripts/cycle.py | 4B3D5A05E26E1265CFDE8A624C8CD25ED5CED1761E64C2A29B153463B8D50217 | 0 | 0 | 0 |
| .agents/skills/story-loop-fr/scripts/test_cycle.py | E47A319552BED5132723870FB89BC2DF91BA969901919453A3FF783851B84099 | 0 | 0 | 0 |

## Comparaison et limites

Le contrôle indépendant de d4 et celui du parent avec `python -B tools/diagnostics.py --target 524a1db ../../tmp/inspection-056/reference-final-python.json ../../tmp/inspection-056/candidate-final-python.json` donnent code 0, pass. Périmètre des quatre sources, classes ERROR, WARNING, WEAK WARNING. Zéro nouveau, aggravé, inchangé, amélioré ou résolu par rapport à la référence. Les deux alertes faibles du candidat intermédiaire sont absentes. Empreintes globales au moment de la comparaison avant ajout du présent reçu, référence d6540d0c5feeb895252baa1c35e2b05988385495802866228049f7938218f71b et candidat bfb8e462ed81475e50df56d033002a47a3da6fbff1e0f9d75be6fbab3ba07fd1.

Comptage séparé des TYPO, 90 puis 90 dans cycle.py, 30 puis 33 dans test_cycle.py (deux RENDRE et un bilan imposés par le protocole). Hors de ces sources, les 11 avertissements Python et 8 faibles restent identiques. Les 47 erreurs projet préexistent. Les variations de 26 alertes HTTP et deux CSS touchent deux fichiers identiques à la référence, sans lien avec le workflow Python. Les suggestions linguistiques restent distinctes, dont une suggestion de trait d’union dans l’audit historique. Aucun fichier historique réécrit pour ces constats.

## Complément aux reçus demandé par d3 et d4

Le parent a validé les registres 001 et 003 avec `python -B tools/workflow.py --missions` et leurs chemins respectifs (0). Python 3.13.7, deux passages complets supplémentaires des commandes unittest du reçu 001, codes 0 sur dépôts synthétiques locaux. Les 11 tests outils ont pris 21,107 et 21,166 secondes et les 15 tests du cycle 1,111 et 0,905 seconde. Avec le passage initial, trois passages complets réussis sans modification du code.

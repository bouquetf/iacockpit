# Tâche 001 de la story 057

Révision b10e1de. Mandats et horaires dans missions.json et suivi.md. Contextes séparés, modèles non relevés. JDK 25. Tests Python hors bac pour les dossiers temporaires Windows.

a1 story_realisation, i1 qa_increment, r1 qa_regression, puis a1b, i1b et r1b avec les mêmes rôles. Scripts tools/validation_metrics.py et tools/test_validation_metrics.py. Absence initiale du script (code 2). La relecture a identifié une confusion entre SyntaxError et panne. Reproduction avec `python -B -m unittest discover -s tools -p test_validation_metrics.py -k compiler_failure` (code 1), puis code 65 réservé à SyntaxError. Une panne interrompt le rejeu avec error. Les quatre tests ciblés passent après correction.

`python -B tools/validation_metrics.py` (0) produit build/057/baseline-final.jsonl hors Git, SHA-256 d5fc1b61720473c99a87789c0bf51b9efd52fd5b829d560d4f796d29ccbf85ef. Trois séries défaut, correction, rejeu, neuf phases, 18 appels, aucun réemploi, tokens indisponibles. Durées exploratoires. Contrôle indépendant du rejeu hors durées. Comparaison après activation attendue en 003.

Commandes finales de code 0 sous Python 3.13 et JDK 25

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools` (20 tests)
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` (15 tests)

Relecture r1b favorable, résultats partiels expurgés. Les exceptions remontent au processus appelant.

Critères de la tâche satisfaits. Renommage en task-001-done.md.
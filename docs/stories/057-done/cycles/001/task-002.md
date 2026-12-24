# Tâche 002 de la story 057

Révision b10e1de. Mandats et horaires dans missions.json et suivi.md. Contextes séparés, modèles non relevés. JDK 25. Tests Python hors bac pour les dossiers temporaires Windows.

a2 story_realisation, i2 qa_increment et r2 qa_robustesse. Import absent (1) puis création de tools/validation_evidence.py et tools/test_validation_evidence.py. Huit tests couvrent les invalidations à SHA constant, les interruptions, la corruption, le contrat partagé et le refus de promotion locale. Trois paires donnent 2 puis 1 puis 0 appel par phase, 9 au lieu de 18. Aucun écart de verdict dans le scénario local.

Commandes finales de code 0 sous Python 3.13 et JDK 25

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools` (28 tests)
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` (15 tests)

Contrôle ciblé indépendant favorable, 8 et 4 tests. Relecture favorable pour 002. Un consommateur doit vérifier la sémantique du rapport en plus de son empreinte et laisser priorité au build de confiance en 003. Aucune modification du contrat de diagnostics.py.

Critères de la tâche satisfaits. Renommage en task-002-done.md.
# Tâche 006 · Story 063

[Consigne](../../story/task-006-done.md) · [Registre](missions.json) · [Contrôles et exigences](suivi.md) · 0178e43

fix063c3, rev63c3 et reprise006. La collecte V8 avant retransmission de SIGTERM dans ci/runner/step.sh est couverte par ci/test_report.py. Le témoin Linux passe de deux fichiers sans module à neuf workers mesurés sur vingt fichiers, 275/337 fonctions et 76 tests JUnit conservés. Voir build/suite3/006/baseline.json, linux-final.json et final-tests.json. node --check ci/runner/collect.cjs, python -B tools/workflow.py --story 063 et python -B -m unittest discover -s ci -t . -p "test*report*.py" sortent à 0, 18 tests. La mesure numérique Java et web est confirmée par test_build_checks_history en sortie 0. Le pourcentage du témoin ne décrit pas le projet entier.

NFR-C-006 NFR-C-007 NFR-Q-009 NFR-R-004

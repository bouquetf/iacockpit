# Tâche 002 · Validée

[Critères et commandes](../../story/task-002-done.md) · [Missions](missions.json)

a632 story_realisation, r632 qa_robustesse et inc632 qa_increment favorables, révision 4. ci/report.py et ci/test_report.py. Avant, un succès pouvait masquer un échec entre deux documents (trois tests rouges, code 1). Après, les quatre permutations conservent un échec unique, ligne 27, aucun succès et un signal de rapport incomplet. R-002 et Q-009 confirmées. À gravité égale le premier diagnostic prime, une durée contradictoire devient indisponible.

Commandes du critère code 0, dont python -B -m unittest discover -s ci -t . -p "test*report*.py" (13/13), node --check ci/runner/collect.cjs, GroovyMain ci/jenkins/report_test.groovy sous JDK 25 et workflow. Durées non mesurées. build/reprise/002/{before,after,green,offline,node,groovy,workflow,hashes}.log. C-008 vérifiée dans un autre processus sur données expurgées. Conservation après nettoyage Jenkins à contrôler en 005.

NFR-R-002 NFR-Q-009 NFR-C-008

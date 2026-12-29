# Tâche 004 · Validée

[Critères et commandes](../../story/task-004-done.md) · [Missions](missions.json)

a634 story_realisation, inc634 qa_increment et r634 qa_securite ont reproduit une trace trompeuse et un total négatif. Reprise retry634, avis favorables check634 et verify634, révision 9. ci/python_checks.py lit les objets d’exception, ci/report.py limite les noms au catalogue approuvé ou les pseudonymise, ci/test_report.py vérifie HTML, sentinelle, trace et sous-tests. Maximum huit lignes et 128 diagnostics par catégorie et suite. Une réussite non prouvée ne compte pas. Un détail manquant rend le rapport incomplet. Les diagnostics restent séparés du manifeste #027.

build/reprise/004 et retry004, red.log code 1 avant chaque correction. Après reprise, report.log 17/17 et python.log 4/4, node.log, workflow.log et groovy.log, codes 0 sur les commandes du critère. Exécution Python autorisée après refus d’accès aux temporaires. Durées non consolidées. Confidentialité et cohérence vérifiées sur données synthétiques, survie des rapports et droits à vérifier en 005.

NFR-S-002 NFR-Q-009 NFR-C-007 NFR-C-008

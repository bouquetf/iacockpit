# Tâche 003 · Validée

[Critères et commandes](../../story/task-003-done.md) · [Missions](missions.json)

a633 story_realisation, r633 qa_regression et inc633 qa_increment ont identifié le faux INTERRUPTED entre deux étapes et le défaut de preuve en cas de refus Docker. Reprise ciblée retry633, avis favorables check633 et verify633 avec réserve de concurrence sur C2. Révisions 5 puis 6. Modifications dans ci/broker.py, ci/isolation.py, ci/test_build.py, ci/runner/step.sh, ci/jenkins/Jenkinsfile, reports.groovy et report_test.groovy du même dossier. Le préambule atteste l’entrée dans le script, sans garantir le début de chaque test. Étape suivante bloquée, étape active incertaine UNKNOWN, interruption confirmée INTERRUPTED. Aucun changement de décision #027.

build/reprise/003/repro.log, retry003/red.log et redGroovy.log reproduisent les échecs (1). Après correction, commandes du critère codes 0 sous JDK 25, 13 tests de rapport sans omission et 9 ciblés de soumission, modules et commandes. Voir retry003/{green,groovy,report-final,node,workflow,shell-final,preamble-final,hashes}.log. Relance autorisée après accès temporaire refusé. Durées non consolidées. Un marqueur concurrent de la projection peut rester hors archive et entraîner UNKNOWN. Cette réserve C2 devra être examinée dans l’audit et les essais réels de 005.

NFR-R-001 NFR-R-004 NFR-R-005 NFR-Q-009 NFR-C-008

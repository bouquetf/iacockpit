
# Tâche 001 — module workspace

27 décembre 2026 à partir de 12 h 47, base 7fba426. Missions a1, r1, b1, s1 et i1. Modèles et coût non relevés. Passage du projet couplé aux actions à workspace indépendant avec infrastructure commune. Le serveur compose la route transverse. Fichiers dans workspace, infrastructure, src, Gradle racine, tools/verify_modules.py et web/tests/e2e/workflow.test.ts. Contrats, tables et identifiants inchangés.

Voir build/032/evidence.md pour la matrice NFR A/E, S, R et Q et les commandes détaillées. gradlew.bat verifyModules test --tests "*ProjectResourceTest" donne 24 succès. 5 autres tests de référence et frontière, paquet, Checkstyle, typage, lint, 10 parcours Chromium, trois contrôles axe, redémarrage PostgreSQL jetable, graphes négatifs, contrat et 35 fichiers clients conformes. Codes 0. Avertissements de packages répartis.

L’extension autorisée pour la reprise corrige le constat final périmé du rapport dans ci/qualify_probe.py, ci/evidence.py, ci/test_build.py, ci/test_broker.py. Chemin de la ressource et trois motifs Gradle reproduits puis corrigés. python -B -m unittest -v ci.test_broker.QualificationTests ci.test_broker.EvidenceTests ci.test_build.ModuleReportTests donne 24 succès, code 0, build/032/retry-green.log. python -B tools/workflow.py --story 032 et git diff --check réussis. Relecture favorable. Prompt task-001-done.md. Suite complète et diagnostic indépendant en audit.

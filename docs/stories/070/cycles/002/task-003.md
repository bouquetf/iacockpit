# Tâche 003 terminée — B03 B04 B05 M01

28 décembre de 16 h 54 à 17 h 26, environ 32 minutes, story/070 à 9a7b13e. Auteur story_realisation a723 jusqu’à 17 h 05, qa_securite r723 et qa_increment i723 jusqu’à 17 h 07. Reprise a723b puis relectures r723b et i723b sur la substitution du reçu, avis favorables à 17 h 17. Contextes distincts, sans substitution, modèles et coûts non exposés. Périmètre et mandats dans missions.json. Changements en anglais sous ci/ dans promotion.py, evidence.py, deployment.py, broker.py, snapshot.py, jenkins/Jenkinsfile, test_broker.py, test_deployment.py, test_sync.py et test_cluster.py.

Commandes et journaux sous build/070/c2, dossiers a723 et a723b (rapport.md, empreintes et diff). Premier candidat 9cc5065e, reproduction 7 échecs sur 10, code 1, puis 25/25 en 64,341 s. Vérification indépendante confirmant que la substitution en transit pouvait afficher qualified malgré le refus de promotion. Reprise B05, 4 échecs avant, 25 réussites après, simulation Groovy 10 écarts sur 16 avant, aucun après. La référence de comparaison est déposée atomiquement hors de la boîte de réponse par le courtier et comparée avant conclusion. Une seule référence courante par agent. Image épinglée, cmp disponible, utilisateur 1000 sans droit d’écriture dans /run.

Candidat ba641df76a64b405ebe689750d5b5f23c4fe4f8c87bae41b5f20e16eb4f81cce. Plan synchronisé, contrôles rapides et deux avis favorables avant intégration. Codes 0 sans cumul des suites.

- python -B build/070/c2/check.py r723b fast — 48 réussites en 38,874 s, syntaxe et liens.
- python -B -m unittest ci.test_cluster.ClusterTests.test_stage_replies_and_offline_diagnostics — 1 scénario de 12 builds en 174,036 s, 003cluster.log.
- python -B -m unittest ci.test_ci ci.test_broker ci.test_deployment ci.test_deployment_runtime — 162/162 en 276,698 s, 003.log.
- python -B tools/workflow.py --story 070 et git diff --check — codes 0, NFR manuelles. Aucun nouvel avertissement relevé, inspection IDE non mesurée.

NFR-C-002 et 003 — reprise liée, perte d’agent et sérialisation conservées. NFR-C-006 et 007 — 12 décisions conformes, master actuel sans cible et avec ses parents et son archive, refus immédiat après changement de cible ou coupure, revue et bascule protégées. Aucun remplacement de preuve accepté. NFR-C-008 — erreurs visibles, absence du témoin et diagnostic hors ligne à 80 et 120 colonnes sur PASS et REUSED, modes BUILD ONLY et METADATA ONLY non promouvables. NFR-C-010 et 011 — inventaires initial.txt et after003.txt identiques. M01 infirmé en simulation, deux scans en panne préservent ACTIVE, un unique retrait de RETIRED au retour du réseau. Nettoyage différé pendant la panne. TEST simulée, aucune installation personnelle. La qualification réelle du paquet reste en 004.

Destination story/task-003-done.md après contrôle d’empreinte. Aucun exemple associé.

# Reçu task-004 — clôture

Base a9f96ce, candidat 22d7bed40597d172a44c63b1c785748fa94e11ce2b7178dc5b5409d5f6f6d880. Missions a4 fix_backend, r4 qa_regression, i4 qa_increment. Horaires locaux dans suivi.md, durées individuelles approximatives. Modèles et coûts non exposés. Lecture indépendante et tests synthétiques sur doubles, sans service. Seul l’auteur a modifié le produit.

- NFR: NFR-Q-009

B03 CA1 Q9. Deux tests en échec avant (before.txt, code 1) dont Missing installed application version, cinq réussis après (after.txt). Inspection simulée par ID immuable. Manifeste Compose avec provenance et image, format promu inchangé, contrôle de concordance, refus avant remplacement. Guide complété. Revue SOLID DRY KISS YAGNI favorable.

Fichiers modifiés : tools/recovery.py, tools/test_deploy_local.py, tools/test_recovery.py, docs/guides/deploiement-local.md. Rapports sous build/iac064/22d7bed40597d172a44c63b1c785748fa94e11ce2b7178dc5b5409d5f6f6d880/. Preuves de reproduction sous build/iac064/a4/ ou dans ce reçu.

- python -B -m unittest discover -s tools -p test_recovery.py — code 0, 21236 ms. Ran 27 tests in 21.003s
- python -B -m unittest discover -s tools -p test_deploy_local.py — code 0, 537 ms. Ran 15 tests in 0.261s
- python -B tools/workflow.py --story 064 — code 0, 309 ms.
- python -B -W error (compilation en mémoire des scripts de récupération et de déploiement) — code 0, 97 ms.

Avis favorable après vérification. Pas de changement HTTP. Recette réelle et suite complète réservées au candidat final. Prompt inchangé renommé task-004-done.md.

# Runner hors ligne — tâche 001

Le 23 décembre 2026, story/026-build bf0c614 avec incrément local. Missions distinctes sans historique commun, modèles non relevés. author02601 de 01 h 45 à 02 h 03, ci/runner (Dockerfile, prepare.py, probe.py, contract.mjs, step.sh, verify.gradle et wrapper.sha256), ci/test_runner.py et ci/README.md. Avant, module de test absent, code 1. Après, 31 tests verts et six étapes passées. Ci26b sans diagnostic sur 29 fichiers. inc02601 et rev02601 vers 02 h 01 à 02 h 04, avis défavorables sur C6. Les contrôles ne prouvaient pas la présence du client.

fix02601 de 02 h 05 à 02 h 15, reprise ciblée des scripts de vérification, contrat, sonde, tests et guide technique. build/fix026-before.log reproduit un faux succès avec buildWeb ignoré et copyWeb sans source. Le runner exige désormais les deux et compare types et octets de la page et des entrées JavaScript et CSS du paquet extrait avec web/dist.

- python -B -m ci.runner.prepare, code 0, image cbff5ff6a435d5f24d3c095215d53a2e7a11e02f4ab1d8eae890ac465fb29ee4.
- python -B -m ci.runner.probe, code 0, 118,54 s, PostgreSQL 17, Flyway, 76 Vitest, 40 entrées client, page et deux ressources. Empreinte du tar 5d7f6aab9714d9db46fb9a929eb6b6d86a24a2d1d9f2b1cc1fab437db1b6e21b. Ne pas en déduire une reproductibilité binaire entre tentatives.
- Même commande avec --witness web-skipped, skipped, drift, missing et consumer séparément, cinq refus attendus code 1 sans étape dépendante, voir build/fix026-*.log. Pas de ressource temporaire restante.
- python -B -m unittest ci.test_runner ci.test_ci, code 0, 32 tests en 127,409 s. Conserver les notifications externes JVM et générateur OpenAPI et les avertissements React act préexistants, aucune désactivation. Contrôle PyCharm Project Default ci26d, 29 fichiers avec empreintes et zéro diagnostic. Couverture spécifique Groovy à confirmer en validation.

ifix02601 et rfix02601 vers 02 h 14–16, revue indépendante de C6 favorable. Le parcours Jenkins et l’archivage des preuves restent à réaliser dans la tâche 002.

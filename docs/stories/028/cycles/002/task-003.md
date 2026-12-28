# Tâche 003 · Terminée

Candidat local story/028 sur 0745fbc, cycle 002. Mandats [registre](missions.json), modèle non communiqué.
a3 story_realisation depuis 2026-12-27 13:52:56, délai jusqu’au reçu 467 s (attente incluse).
r3 qa_securite depuis 2026-12-27 13:56:34, délai jusqu’au reçu 249 s (attente incluse).

B01. Les commandes et la résolution du moteur isolent stderr dans ci/deployment_runtime.py. ci/test_deployment_runtime.py vérifie succès, refus, expiration, maintien de la version saine et corrélation. Marqueur avant (1), aucun après (0), NFR-S-002 S-004 Q-009 vérifiés. Avis r3 favorable et trois exceptions simulées sans marqueur. Renforcement facultatif du test permanent des traces.
Python 3.13.7, Node 24.22.1, JDK 25.0.5.1. python -B -m unittest ci.test_deployment_runtime ci.test_deployment ci.test_broker 100 succès en 101,671 s. node --test ci/proxy.test.cjs 3 succès. python -B tools/workflow.py --story 028 code 0, correspondance historique manuelle. gradlew.bat quarkusBuild et python -B -m ci.probe_deployment codes 0. Deux instances, rejeu, refus, clavier et axe, nettoyage en 92,991 s. Reçus simulés. Voir build/wave2/a3-*.log, package.log et probe3.log.

[Prompt](../../story/task-003-done.md)

# Tâche 004 · Terminée

Candidat local story/028 sur 0745fbc, cycle 002. Mandats [registre](missions.json), modèle non communiqué.
a4 story_realisation depuis 2026-12-27 14:00:44, délai jusqu’au reçu 541 s (attente incluse).
r4 qa_securite depuis 2026-12-27 14:05:35, délai jusqu’au reçu 249 s (attente incluse).

B02. ci/deployment_runtime.py utilise une configuration CLI temporaire vide par commande et limite les variables transmises. ci/test_deployment_runtime.py contrôle les trois rôles. NFR-S-002 S-006 Q-009 et volet isolation C-010 satisfaits. Relecture favorable. Test facultatif du changement de contexte après découverte du moteur.
Python 3.13.7, JDK 25, Node 24.22.1. python -B -m ci.test_deployment_runtime de 1 à 0, proxy hérité de 3/3 à 0/3 avec témoin positif. python -B -m unittest ci.test_deployment_runtime ci.test_deployment ci.test_broker 101/101 en 93,555 s. node --test ci/proxy.test.cjs 3/3 et python -B tools/workflow.py --story 028 codes 0, NFR historiques manuels. gradlew.bat quarkusBuild puis python -B -m ci.probe_deployment codes 0, 79,539 s, deux instances, refus et nettoyage avec reçus simulés. Voir build/wave2/a4-summary.json, a4-*.log, package4.log et probe4.log.

[Prompt](../../story/task-004-done.md)

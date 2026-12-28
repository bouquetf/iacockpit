
# Tâche 001 — journal de déploiement

Base 7fba426, 27 décembre 2026, 12 h 47 à 13 h 02. Auteur a1, relecture r1, reprise b1, relecture s1 et contrôle i1. Modèles et coût non relevés. Périmètre ci/deployment.py, ci/test_deployment.py, ci/evidence.py, ci/service.py et ci/test_broker.py. Initialement aucune mise en file. Désormais une promotion PASS avec configuration locale alimente le journal par tentative et le watcher revalide les preuves avant bascule.

Reprise unique après deux défauts reproduits dans build/retry28-red.log. Le rejeu pendant nettoyage est conservé et le retrait d’une branche ne bloque plus les autres. Voir build/retry28-green.log. python -B -m unittest ci.test_deployment ci.test_broker donne 92 succès, code 0, build/retested.log. python -B tools/workflow.py --story 028 et git diff --check donnent 0. Revue indépendante favorable. Prompt task-001-done.md.

R1–R5, S2/S4/S6 et C6–8 vérifiés sur journal et doubles par les refus et reprises, sans adresse invalide publiée. Q1/Q6/Q7/Q9 contrôlés sur le diff Python. C2/C3/C10/C11 restent à confirmer en environnement réel avec le runtime en 002. Aucun déploiement réel ni décision de livraison.


# Tâche 013 — budget après redémarrage

Story/025-ci 8661456 et incrément local, 23 h 44 à 23 h 53. Missions a613 i613 r613 en contextes distincts, modèles non relevés. Seul ci/test_ci.py modifié, anglais vérifié. 37 s restaient admises, 42 s sont rejetées. Voir build/validation/a613 et probe.py, 24 cas synthétiques code 0. Le premier essai réel 613b comptait deux messages Sleeping for. La trace distingue désormais une seule étape de pause et un seul départ, même après reprise. python -m unittest ci.test_ci.JenkinsTest.test_controller_restart_keeps_one_timeout_budget -v code 0, cycle613c-focus.log confirme 12 000 ms avant interruption et expiration à 30 591 ms. La suite prouve la fin de la relance sur agent restant après les deux expirations. Budget 1 800 s testé en accéléré. Vérification des deux secrets bruts limitée aux consoles des builds de test. Images et chronologie dans chaque journal.
Sur les 21 empreintes concordantes de cycle613c.json sous build/validation/jenkins-live-inspect, PyCharm 2026.3.2 inspect sur cycle613c-project, profil Project Default de HEAD, SDK Python 3.13, -v2, 21 chemins analysés et aucun diagnostic ci/. Python 3.13.7, Docker Linux 29.9.2, Compose 5.6.1. Commandes du coordinateur, codes 0 sur projets jetables sous Windows.

- python -m compileall -q ci et docker compose -f ci/compose.yaml config -q
- python -m unittest discover -s ci -v, 29 succès sans saut en 122.120 s, expirations ['15594', '15577', '15135', '30579'] ms. Voir cycle613c-tests.log
- python -B -m ci measure, huit admissions, pic deux, maximum à chaud 1.818 s sous 60 s. Nettoyage 2.190 s. Voir cycle613c-measure.log et cycle613c-cluster.log.

Avis favorables i613 et r613. Q03 résolu. Clôture task-013-done.md.

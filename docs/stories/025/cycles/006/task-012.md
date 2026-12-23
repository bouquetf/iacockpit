
# Tâche 012 — préserver le suivi en cas de réponse invalide

Story/025-ci 8661456 et incrément local, 23 h 36 à 23 h 44. Missions a612 i612 r612 en contextes distincts, modèles non relevés. Seuls ci/client.py et ci/test_ci.py modifiés, anglais vérifié. Reproduction AttributeError puis sqlite3.ProgrammingError et 25 succès ciblés sans saut après correction de la validation des objets imbriqués et identifiants. Voir python -m unittest ci.test_ci.MonitorTest -v, build/validation/a612, red.txt red-fields.txt final.txt. Après refus du bac, essais hors bac. Sur réponses simulées, status restitue le dernier état avec code 1 et watch retrouve la tentative sans second POST. Aucune promesse de mise à jour atomique de plusieurs tentatives.
Sur les 21 empreintes concordantes de cycle612g.json sous build/validation/jenkins-live-inspect, PyCharm 2026.3.2 inspect sur cycle612g-project, profil Project Default de HEAD, SDK Python 3.13, -v2, 21 chemins analysés et aucun diagnostic ci/. Python 3.13.7, Docker Linux 29.9.2, Compose 5.6.1. Commandes du coordinateur, codes 0 sur projets jetables sous Windows.

- python -m compileall -q ci et docker compose -f ci/compose.yaml config -q
- python -m unittest discover -s ci -v, 29 succès sans saut en 135.050 s, expirations ['15573', '15560', '30649'] ms. Voir cycle612g-tests.log
- python -B -m ci measure, huit admissions, pic deux, maximum à chaud 1.914 s sous 60 s. Nettoyage 2.241 s. Voir cycle612g-measure.log et cycle612g-cluster.log.

Avis favorables i612 et r612. B06 résolu. Clôture task-012-done.md.

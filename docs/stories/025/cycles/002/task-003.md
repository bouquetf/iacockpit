# Tâche 003

Story 025 sur 8661456 et incrément local. Missions a3, i3, r3 selon missions.json, contextes distincts, modèle non relevé. Fin à 16:40:38. Fichiers et contrôles selon le [prompt](../../story/task-003-done.md).

Début 16 h 35. Reproduction à 1 799 et 1 800 s. queue_db.py v3 persiste début et échéance, runner.py déduit le temps de création. Mise à jour test_ci.py et README.md. 23 tests en 9,335 s et 8 sondes, maximum hors échauffement 1,522 s, pic 2, zéro résidu. Relecture favorable. Horloge simulée et expiration accélérée, horloge stable nécessaire entre reprises. Une origine incertaine en migration expire la tentative. Le nettoyage peut différer le résultat.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci, python -m unittest discover -s ci -v, python -m ci measure sur dépôt et conteneurs jetables. Codes 0. Prompt clos après relecture.

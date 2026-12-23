# Tâche 004

Story 025 sur 8661456 et incrément local. Missions a4, i4, r4 selon missions.json, contextes distincts, modèle non relevé. Fin à 16:46:11. Fichiers et contrôles selon le [prompt](../../story/task-004-done.md).

Début 16 h 41. Ancien enchaînement reproduit, perte du signal stop et garde de 4 s dépassée. measure.py, service.py, README.md, test_ci.py. Initialisation avant première série et annulation locale. i4 confirme 25/25 en 10,355 s, 8 sondes, maximum 1,966 s et aucun résidu. r4 favorable. Garde de 8 s pour erreur précoce sans sonde active. La reprise du verrou réinitialise stop avant assertion et la CLI garde un diagnostic générique.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci, python -m unittest discover -s ci -v, python -m ci measure sur dépôt et conteneurs jetables. Codes 0. Prompt clos après relecture.

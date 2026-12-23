# Tâche 002

Story 025 sur 8661456 et incrément local. Missions a2, i2, r2 selon missions.json, contextes distincts, modèle non relevé. Fin à 16:34:47. Fichiers et contrôles selon le [prompt](../../story/task-002-done.md).

Début 16 h 22. B01 reproduit par simulation puis migration v2, réservation persistante et contrôle sous verrou. a2 et i2 obtiennent 18 tests verts et huit sondes. r2 démontre une création tardive avec deux lancements. Reprise unique a2b dès 16 h 29 sur runner.py, test_ci.py et README.md, test en échec avant séparation create/start. i2b confirme 20/20 en 9,371 s et 8/8, pic 2, maximum à chaud 1,521 s. r2b favorable après examen de la création tardive et du démarrage différé. Incidents simulés. Une création tardive peut laisser un conteneur inerte, arrêter les anciens clients avant migration.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci, python -m unittest discover -s ci -v, python -m ci measure sur dépôt et conteneurs jetables. Codes 0. Prompt clos après relecture.

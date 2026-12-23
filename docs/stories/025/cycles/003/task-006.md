# Tâche 006

Story 025 sur 8661456 et incrément local. Missions aj6, ij6, rj6 selon missions.json, contextes distincts, modèle non relevé. Fin à 20:43:02. Fichiers et contrôles selon le [prompt](../../story/task-006-done.md).

Début 20 h 27. Sur le prototype B03 reste running à 2 800 et 4 600 s. Retrait de queue_db.py et runner.py au profit de client.py et registry.py. Adaptation de source.py, service.py, __main__.py, example.json, jenkins/Jenkinsfile, measure.py, test_ci.py et README.md. Sauvegarde v3 hors sources. 14 tests Jenkins et adaptateur en 90,98 s. python -m ci measure code 0 en 45,42 s, huit succès, pic 2, maxima à chaud 1,540 / 1,845 / 1,746 s. Perte d’agent, deux ABORTED en 15,519 et 15,488 s pour 15 s configurées. Après redémarrage du contrôleur 30,551 s pour 30 s. Relecture favorable pour les métadonnées. Une demande incertaine reste unknown sans réémission automatique. Aucun processus candidat avant #026.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, Docker Compose Linux isolé. Codes 0. Prompt clos après relecture.

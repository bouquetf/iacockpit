# Tâche 007

Story 025 sur 8661456 et incrément local. Missions aj7, ij7, rj7 selon missions.json, contextes distincts, modèle non relevé. Fin à 20:53:38. Fichiers et contrôles selon le [prompt](../../story/task-007-done.md).

Début 20 h 43. Test rouge de code 1 avant correction après réservation et avant POST. client.py et registry.py sérialisent l’envoi et l’arrêt. Tests et documentation dans test_ci.py et README.md. Preuve build/validation/jenkins007/report.json, 21 fichiers stables. Suite de 20 tests en 103,511 s. python -m ci measure code 0 en 45,624 s, huit succès, pic 2, maximum à chaud 1,892 s, démarrage 7,393 s et nettoyage 2,190 s. Relecture favorable. Une commande qui ouvre le registre après stop peut soumettre. Réserve sur retry annulé avant réservation, code 0 sans enfant. Aucun arrêt rétroactif des demandes déjà transmises.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, Docker Compose Linux isolé. Codes 0. Prompt clos après relecture.

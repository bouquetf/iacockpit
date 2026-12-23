# Tâche 008

Story 025 sur 8661456 et incrément local. Missions aj8, ij8, rj8 selon missions.json, contextes distincts, modèle non relevé. Fin à 20:27:12. Fichiers et contrôles selon le [prompt](../../story/task-008-done.md).

Début 20 h 15. Création de ci/compose.yaml, ci/jenkins/ et ci/test_cluster.py, adaptation de ci/README.md et ci/.gitignore. Jenkins LTS 2.580.3 et deux agents WebSocket. Le pont ui du contrôleur rétablit la publication locale absente avec les seuls réseaux internes. docker compose -f ci/compose.yaml config -q et python -m unittest ci.test_cluster -v codes 0. Contrôle indépendant 26 tests en 33,872 s dont 25 du prototype. Test cluster rejoué en 23,439 s, historique et file après recréation, 6 champs refusés avant agent. Essai auteur délai 7 s sur pause 30 s, résultat ABORTED. Relecture favorable. Après échec d’export, choisir un nouveau dossier privé. Aucun test de build candidat avant #026.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, Docker Compose Linux isolé. Codes 0. Prompt clos après relecture.

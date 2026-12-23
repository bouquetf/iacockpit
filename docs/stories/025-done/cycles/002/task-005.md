# Tâche 005

Story 025 sur 8661456 et incrément local. Missions a5, i5, r5 selon missions.json, contextes distincts, modèle non relevé. Fin à 16:50:56. Fichiers et contrôles selon le [prompt](../../story/task-005.md).

Début 16 h 46. a5 confirme les trois codes 0, 25 tests et huit sondes réussies, 1,579 s à chaud, pic 2, aucune sonde résiduelle. Aucun changement produit. i5 et r5 valident les 12 empreintes dans build/validation/ide025/hashes.txt. results.json SHA256 89E14E240E1BA9537B50C7368E081D6C91BB4373CFC18E03D55BFDD0A6F79655. Neuf chemins relatifs introuvables dans le projet IDE principal. Chemins absolus à titre indicatif, 32 erreurs, 3 avertissements et 83 faibles SQL. Pas de preuve du SDK, des plugins, de l’indexation ou du profil actif. Q01 reste bloquante, reprise externe sur racine indexée.

Contrôle ciblé avec Python 3.13 à la racine, python -m compileall -q ci, python -m unittest discover -s ci -v, python -m ci measure sur dépôt et conteneurs jetables. Prompt ouvert.

# Tâche 001 ouverte — 25 décembre, 23h02–23h14

Base edca17d story/066-validation, modèle non relevé. [Registre](missions.json), [prompt](../../story/task-001-done.md), [plan](plan.json). Avant a1, commande absente. Deux auteurs successifs autorisés sur les sept chemins du registre. a1 les a créés ou modifiés, a1b a touché les trois modules Python et le guide. Aucun changement de service ou autre story. Remplacement du projet SQLite par verrou système et écriture atomique, voir [conception actualisée](../../conception.md).

a1, i1 et r1 de 23h02 à 23h10. 13 tests ciblés verts, contrôles généraux au suivi. Relecture défavorable sur suspension, attente hors phase et risques inconnus. a1b de 23h10 à 23h12, sept échecs reproduits puis 16 réussites en 1,177 s. Élévation Windows ciblée après refus des répertoires temporaires. i1b et r1b indépendants de 23h12 à 23h13, puis sonde du coordinateur. Aucun test de service, aucun script de publication.

- Python 3.13.7 Windows, `python -B -m unittest discover -s tools -p test_validation_plan.py` i1b 16 tests en 1,164 s, code 0. Changements isolés et mixtes, interruption simple, parallélisme et trois défauts ciblés couverts. N2 conforme sur les scénarios, N3 conforme sur horloge simulée. Trois répétitions 6 puis 3 appels simulés, temps du plan seul 0,258–0,262 puis 0,411–0,423 ms. Aucun gain Jenkins établi.
- `python -B tools/workflow.py --story 066` et `git diff --check` codes 0, avertissements de conversion LF/CRLF. Premier exemple du guide vérifié. Trois paires de processus Python sur trois états neufs, chacune start et join. POSIX non testé.
- **N1 non conforme**. r1b puis coordinateur, état JSON réel isolé build/066-probes-final/return.json. Avec candidate() du test, appeler coordinate sur plan(A) sync 0, reserve 1, puis sync 1 avec budget faux, sync 2 sur B dont application change, sync 3 sur A original puis reserve 4. Deux start en révisions 1 et 4 sans arrêt confirmé. stop_required vrai en 2 puis faux en 3. tools/validation_reservations.py lignes 59–62. Ne pas clôturer C3. Reprise ciblée épuisée.
- IDE get_file_problems errorsOnly false sur chemins absolus des trois nouveaux Python. Aucune entrée retournée. Snapshot edca17d, référence 267bf594345a045e92248f126b1f853485d4cf34e33591c655cc65a8fdd24795, candidat 4095a6927fcab23c3abbb97f337bc3b9a47e91b0d3ce1840e93a11e7e54be293 identique avant/après sur le périmètre antérieur à ce reçu. Chemin relatif tools/validation_plan.py introuvable malgré projectPath du worktree, SDK déclaré temurin-25. Racine active, profil, plugins et indexation non attestés, instances utilisateur ouvertes. Comparaison non concluante. Ne pas réattribuer le snapshot aux pièces ajoutées ensuite.

## Suites finales après a1b

Du 25 décembre 23h12 à 23h14. Python 3.13.7 Windows, élévation pour dossiers temporaires. Toutes les commandes ont rendu 0. Aucun fichier produit changé pendant les suites.
- `python -B -m unittest discover -s tools` 66 tests en 102,831 s, dont les 16 ciblés. Appels simulés 6→3 chaque paire. Millisecondes observées de calcul du plan 0,2593→0,4076 / 0,2587→0,4113 / 0,2834→0,4501.
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` 16 en 1,268 s.
- `python -B -m unittest discover -s .agents/skills/story-docs/scripts` 4 en 2,018 s.

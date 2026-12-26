# Tâche 003 — Deux alertes Python

26 décembre 2026 à partir de 01h06, story/066-validation et base edca17d. [Registre](missions.json), [plan](plan.json), modèle non relevé. Les deux fichiers non suivis ont été sauvegardés dans build/066-ide/initial avant intervention. Avant correction, l’export natif et la comparaison dans build/066-ide/review/collecte.md établissent deux nouveaux diagnostics faibles, PyInconsistentReturnsInspection et PyPep8NamingInspection.

- a3 a modifié uniquement tools/validation_reservations.py et tools/test_validation_plan.py. Une sortie explicite après le verrou, décisions et écritures toujours sous verrou. Préparation indépendante dans les dix tests de réservation avec addCleanup. Aucun changement de contrat, de guide ni de profil.
- Windows, Python 3.13.7. `python -B -m unittest discover -s tools -p test_validation_plan.py` code 0 après élévation ciblée pour WinError 5 dans les répertoires temporaires. 22 tests en 6,385 s pour a3 puis 6,383 s pour i3. r3 confirme en mémoire la parité des résultats, erreurs et écritures sur 160 combinaisons. Assertions conservées. Les futurs tests doivent appeler la préparation explicitement.
- Sonde multiprocessus du coordinateur identique au cycle 002. Trois fichiers neufs, neuf retours avant confirmation refusés sans écriture et neuf paires de reprises avec arrêt simulé. Un seul démarrage par paire, puis rattachement, code 0. POSIX et Jenkins non exécutés. Aucun gain de temps Jenkins déduit.
- `python -B tools/workflow.py --story 066` et `git diff --check` codes 0, avertissements LF vers CRLF hors des deux scripts. SHA-256 corrigés, validation_reservations.py B07AF4CCBE25177F932D2C257F233E1FBF88850570BD0B43297DCF6533071A88 et test_validation_plan.py 8B9C6E9DDC3ABA82FF1FB6AB20A3425EB222E6F6D9D793076F8E0AAE15EF2683. La disparition des alertes relève de la comparaison 002.

## Contrôles généraux après relecture

26 décembre 01h10 à 01h11. Codes 0 avec élévation ciblée pour les dossiers temporaires. 92 tests au total.
- `python -B -m unittest discover -s tools` 72 en 82,197 s, dont les 22 ciblés. Appels simulés 6→3 dans les trois paires, calcul observé en ms 0,1368→0,2307, 0,1356→0,2228 et 0,1325→0,2221.
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` 16 en 0,752 s.
- `python -B -m unittest discover -s .agents/skills/story-docs/scripts` 4 en 0,902 s.

Fin de la correction 003. Qualification distincte dans 002.

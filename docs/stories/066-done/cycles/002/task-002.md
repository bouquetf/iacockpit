# I01 — Comparaison en attente

25 décembre, 23h55–23h56. Worktree story/066-validation, ancêtre commun unique et HEAD edca17d8fe9391722547fd3491e795f0182eb00e. Mission a2 collecte uniquement. Aucun changement de code, test, seuil ou profil. Aucune seconde inspection CLI. [Exigences](../../story/task-002-done.md).

## Cible et couverture

Les trois nouveaux fichiers sont absents à la référence selon git ls-tree. Sur le candidat, SHA-256 de tools/validation_plan.py FAB8569B10ABA66B338C5E6DE50B18498661B33CF304036246BE8AEB495F8324, tools/validation_reservations.py C9550827BEE24C38F9A980E14246ADEEDFFE9B11ABD21F13BFCF8CF8DD1956E4 et tools/test_validation_plan.py 542AA791A8399365D2660F222FFA83CEB82341F3A21C7F993EB0163A4634D736.

Profil versionné Project_Default.xml inchangé 592FA944950D89BF356CE9DF767FF8F9904F1E8289EF9FC641016CCFB9EFC931. Installation IU-263.9005.84, JBR 25.0.5.1, JDK 25 local et temurin-25 déclaré. Plugins Python présents sur disque. Le connecteur list_directory_tree sur tools avec projectPath explicite sous les deux syntaxes renvoie tools, 17 fichiers, aucun des trois scripts. Racine active incorrecte. Indexation, SDK, JVM Gradle, plugins et profil actifs non attestés. Instance utilisateur ouverte sans fenêtre accessible par l’outil d’interface. Aucun export isolé disponible. Environnement Linux local sans JDK ni IntelliJ Linux détecté.

## Commandes et résultats

- `python -B tools/diagnostics.py --target edca17d --snapshot` avant et après vérification, code 0. Référence 267bf594345a045e92248f126b1f853485d4cf34e33591c655cc65a8fdd24795, candidat 94bded657d52482a0883b683f3bf5b6e953f9cb8fcc98ddce36a19431c7817e0, identiques avant/après, avant rédaction du présent reçu.
- `python -B tools/diagnostics.py --target edca17d ../reference.json ../candidate.json` code 2 pending, aucun export.
- `python -B tools/validation_summary.py --target edca17d --reports ../reference.json ../candidate.json` code 2 wait, une paire requise et manquante, aucun réemploi. Jeton 63d739f62148796391ad697f6a451c56dd445f2215877b060e63b8650ff1d419 lié au contrôle précédent. Pas de relance à preuve identique. Cinq classes indéterminées, aucune affirmation de non-régression. Attendre la couverture réelle, vérifier la fraîcheur sur les deux copies et renouveler les empreintes après toute modification.
Environnement du coordinateur vérifié avec la même commande python -B, Python 3.13.7. a2 ne trouve pas de paire exploitable. i2 et r2 confirment la pause sur pièces sans nouvelle exécution.

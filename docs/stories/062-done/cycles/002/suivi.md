# Reprise de la story 062

État précédent et modifications locales préservés. Seules les tâches du plan sont autorisées. Aucun engagement de livraison. [Préparation](../../preparation/missions.json).

- [Tâche 002](task-002.md) validée.

- [Tâche 003](task-003.md) validée.

- [Tâche 004](task-004.md) validée.

## Qualification du collecteur sur la révision 6

Candidat du plan 4879b8dddde1cd56074a85358069bf2fc3cc27b439bf32dee44d9027b4397015. La première comparaison build/reprise/f0b9c4b82961/summary.json attendait des profils identiques. Les configurations de référence LF et de travail CRLF sont égales après normalisation vérifiée, rapport conservé avec le jeton initial. La comparaison dans lf/ puis build/validation062/summary.json actualisée pour les reçus réussit avec quatre paires. Compilation, Checkstyle, typage et ESLint sans diagnostic sur copie isolée. Aucun changement de source couverte entre la collecte et cette comparaison.

Après les avis indépendants, sous JDK 25 avec QUARKUS_HTTP_TEST_PORT=0, gradlew.bat --offline --max-workers=2 -x installWeb checkstyleMain test --tests "*Tracking*" et npm.cmd --prefix web test -- Tracking réussissent avec 4 tests chacun. python -B tools/workflow.py --story 062 réussit avec association NFR manuelle. build/reprise/quick.log et web.log. Pas de réservation finale.

Les trois essais ci-dessous utilisent powershell.exe -NoProfile -File avec une variante privée du lanceur pour imposer un réseau disponible et un périmètre ciblé. Aucune référence visuelle modifiée, aucune base personnelle. Chaque pile a été retirée.

- build/next062/ui.ps1, code 1, build/reprise/ui.log et build/validation/iac-ui-af6cfff0e1e9/artifacts. Le premier test à 320 px passe en 31,5 s. Le test suivant à 1280 px échoue à la ligne 48 après 65 s. La liste affiche Unable to load projects. Le premier test crée un refus persistant pour son projet. Le lien causal reste à confirmer.
- build/reprise/single.ps1, code 0 sur une pile neuve iac-ui-5a8d73f31005, build/reprise/single.log. Le test à 1280 px seul réussit. La paire reste en échec.
- build/reprise/live.ps1, code 0, build/reprise/live2.log. Après correction d’un argument Compose du lanceur privé, la pile iac-ui-bb208daa31d4 a relié deux stories synthétiques, le vrai collecteur, la passerelle et Chromium. La dépendance bloque une story sur deux. Du signal précédant l’écriture de l’événement CI à l’affichage de la tentative 2, 5 356 ms pour une cible de 6 000 ms, dont 267 ms incluant une attente de 250 ms reproduisant la période de collecte. Mesure ponctuelle, pas une garantie de délai.

- [Tâche 005](task-005.md) ouverte.

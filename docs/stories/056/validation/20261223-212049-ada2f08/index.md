# Validation 056 — GO avec réserves

Le 23 décembre 2026, audit local de la [story entière](../../story.md) sous [regressions-v1](../../cycles/003/plan.json). Branche story/056-regressions, cible et ancêtre commun 524a1db2bf39d850a0605adcd72f505a7ff08095, HEAD ada2f08ee0eb2ccbddb6d8e786db7d240250019b. Index Git vide. Le candidat comprend les changements locaux de tools/test_diagnostics.py, les tâches 001 et 004 renommées sans changement de contenu et les pièces de suivi. Les réglages locaux .idea sont hors livraison. Audit sans correction ni publication.

## Critères et preuves

| Critère | Risque et résultat attendu | Vérification |
| --- | --- | --- |
| C1 | Écarter une mauvaise référence ou une fusion sale | tools/diagnostics.py:57–75,118–126 et test_diagnostics.py:69,155,168. Ancêtre commun unique ou premier parent contrôlé, empreintes et métadonnées comparées. Fusion sur données synthétiques |
| C2 | Un déplacement seul ne bloque pas, doublon faible et hausse bloquent | diagnostics.py:77–102,139–156 et tests:69–154. Une occurrence inchangée, une nouvelle, une aggravée. [B01](../../cycles/002/task-002.md) résolu, R096 à deux origines identiques refusé dans les deux ordres, reprise sur origine unique |
| C3 | Ne pas décider sur une preuve absente ou ambiguë | test_diagnostics.py:168–217 et test_cycle.py:101. Profil divergent, absence et péremption donnent 2 puis 0 après collecte valide. Marqueur de blocage externe transmis par le relecteur, PAUSE testée séparément |
| C4 | Figer la politique des nouveaux plans et préserver les archives | cycle.py:92–105,134,155,160,202 et test_cycle.py:113–158. [B02](../../cycles/002/task-003.md) résolu, neuf paires refusées sans écriture sur les deux actions, repli strict. Guide workflow, qa_statique, validation, conversion et livraison alignés |

## Inspections et compilation

Depuis la racine, Git 2.45.1.windows.1 et Python 3.13.7. [B03 du précédent audit](../20261223-185243-524a1db/B03.md) résolu par les [exports vérifiés](../../cycles/003/task-004.md). IntelliJ IDEA et PythonCore 263.9005.84, Project Default, scope 056-python-diagnostics-only, profil normalisé 120ea94360398ff81e79b8c65953233b23bfe30d4782e2ed21bae1613c0917c1. Les 2 706 entrées des catalogues concordent. Les deux profils sur disque ont le même SHA-256 9F46404A58E423B237763959778517D40C281972308B2958A03ECAB8769BADBC avec ajout local ESLint sans effet Python. SDK temurin-25 vérifié dans la configuration. Même périmètre et indexation complète confirmés par l’utilisateur. Le format XML ne liste pas les fichiers sans problème. Les alertes sur les scripts du cycle et les [deux faibles avant correction](../../cycles/003/comparaison.md) dans tools/test_diagnostics.py confirment la présence des deux répertoires.

| Outil et méthode, référence puis candidat | Code et compteurs | new | worsened | unchanged | improved | resolved |
| --- | --- | --- | --- | --- | --- | --- |
| Python -B, compile en mémoire avec warnings always, deux scripts cycle puis les quatre sources | 0, aucune erreur ni alerte des deux côtés | 0 | 0 | 0 | 0 | 0 |
| Inspect Code, rapports complets filtrés sur les mêmes chemins Python, comptage XML indépendant | Sortie IDE inconnue, comparateur 0. Zéro erreur, avertissement ou faible par fichier des deux côtés | 0 | 0 | 0 | 0 | 0 |

Relecture de 28 XML par export, empreintes agrégées 04d938292c846f49a62c62f4d86c94e674517c5ee9c7b0830b8e3caeaa865b65 et 42697b73b286930bd7cbd41ebb54e40b76241cb7c06cd29723e92b7314000544. Seuls TYPO sur cycle.py (90 puis 90) et test_cycle.py (30 puis 33, libellés existants). Les 11 avertissements Python et 8 faibles inchangés ailleurs, les 47 erreurs projet préexistantes et les variations HTTP et CSS de fichiers étrangers inchangés restent hors périmètre.

Comparaison du reçu 004 avec `python -B tools/diagnostics.py --target 524a1db ../../tmp/inspection-056/reference-final-python.json ../../tmp/inspection-056/candidate-final-python.json` sur empreintes d6540d0c5feeb895252baa1c35e2b05988385495802866228049f7938218f71b et bfb8e462ed81475e50df56d033002a47a3da6fbff1e0f9d75be6fbab3ba07fd1. Le reçu, les renommages et les pièces de validation changent l’empreinte globale. Snapshot local avant index, code 0, candidat 1135def3ef994acc333b28a4e7d60e3319cbfd89d3109c5769175dac12c69266. Les SHA-256 des deux sources de référence sur disque et des quatre sources candidates correspondent au manifeste du reçu 004. Les preuves sont réutilisées sur cette base après revue, sans attribuer le code 0 historique à une nouvelle exécution. Relever de nouvelles empreintes à la prochaine collecte.

## Conception et contrôles non fonctionnels

Collecte Git, validation du contrat et classement ont des responsabilités séparées. Niveaux centralisés, politiques inconnues refusées. Aucune hiérarchie substituable. Les consommateurs utilisent une interface réduite. classify traite des compteurs sans dépendre de Git ni du disque. read_plan mutualise la reprise et le bilan. Pas de seconde implémentation du classement, de dépendance ajoutée ou d’abstraction spéculative. Changements de code, commentaires et tests en anglais hors libellés existants. L’alias setUp et le renommage guide_path ne changent aucune assertion.

Les [reçus 001](../../cycles/003/task-001.md) et [004](../../cycles/003/task-004.md) documentent les exécutions Windows sur les mêmes sources, hors bac à sable après refus d’accès temporaire. Pas de rejeu des suites.

| Contrôle | Mesure et décision |
| --- | --- |
| Répétabilité sur dépôts synthétiques locaux | `python -B -m unittest discover -s tools` 11 tests, 23,223 / 21,107 / 21,166 s. Même commande avec `-s .agents/skills/story-loop-fr/scripts` 15 tests, 1,191 / 1,111 / 0,905 s. Six codes 0, zéro échec. Aucun test désactivé repéré, journaux bruts non joints |
| Confidentialité et intégrité | Sous-processus sans shell, contrôles des chemins et des métadonnées, identifiants hachés, assertion contre la divulgation du contexte, aucun changement des plans historiques. La revue reste nécessaire pour la fidélité des entrées |
| Reprise et supervision | Preuve invalide puis valide et blocage externe vérifiés par composants. Refuser les collectes concurrentes si les empreintes divergent. Surveiller les attentes répétées et faux classements par outil |
| Performance exploratoire | Délai Git de 60 s par commande. Lecture de tout le candidat et mémoire liée aux chemins, rapports et plus gros fichier. Durées ci-dessus sans seuil de charge |
| Contrôles de structure | `git diff --check 524a1db -- . ':!.idea'` et `python -B tools/workflow.py` avec et sans --missions sur les registres documentés, codes 0, 19 skills et 37 profils |

UI non applicable. Aucun changement de parcours, contrat HTTP, module Java ou web, base de données ou packaging. Gradle, npm, Playwright et services exclus.

## Portée de la décision et revue humaine

Le [risque déjà documenté](../20261223-185243-524a1db/index.md) d’une égalité de similarité entre contenus différents reste à distinguer du cas B01. En simulant deux sorties Git R098, v2 obtient une occurrence inchangée ou aggravée selon l’origine retenue. La simulation impose le choix Git sans démontrer deux résultats réels sur le même dépôt. Le contrat suit le renommage Git pour les contenus distincts. En présence d’un doute sur l’identité, faire revoir le rapprochement et suspendre la décision jusqu’à clarification. Les sources Python du présent diff ne comportent pas un tel renommage. Le refus conservateur des origines identiques peut déclencher une revue même sans diagnostic concerné.

Pistes facultatives hors des critères figés, tester les deux origines sans simulation et relier le rapport au bilan de bout en bout. Le candidat combiné propre exigera ses propres rapports avec --combined et le SHA du premier parent avant fusion.

## Mandats

[Registre de validation](missions.json) et [registre du cycle](../../cycles/003/missions.json) contrôlés. Le 23 décembre, deux places enfants, contextes neufs en lecture seule. Modèles et frais non relevés. Outils Git, Python et PowerShell. Écritures de d5 limitées au registre et à cet index.

- 21 h 20–21 h 21, v0 et v1 délimitent les impacts et les critères.
- 21 h 21–21 h 22, v2 et v3 contrôlent compatibilité et architecture. Faute de places, d5 réalise localement les passes v4 robustesse, v5 sécurité et v6 performance, sans indépendance supplémentaire.
- 21 h 22–21 h 23, v7 vérifie la couverture de B01 et B02 et identifie les pistes facultatives.
- 21 h 23–21 h 24, v8 confirme la levée de B03. Entre 21 h 24 et 21 h 25, v9 et v10 valident la fraîcheur des preuves et le respect des exigences non fonctionnelles. Pas de vague corrective.
- 21 h 25, v11 confirme les preuves de C1 à C4 et la résolution du blocage B03 récurrent sur les deux précédents audits. v12 confirme la séparation des auteurs et des relecteurs et la [reprise explicite](../../cycles/002/transmis.md), mais demande de compléter les trois passes locales par des regards indépendants. Les registres ne garantissent pas l’isolation technique.
- 21 h 25–21 h 27, v4, v5, v6 reprennent indépendamment les trois passes. v4 recommande de bloquer sur le risque de similarité égale décrit ci-dessus après simulation R099. v5 suggère de renforcer les assertions de confidentialité, déjà présentes pour la valeur privée du contexte, du message et de l’outil (test_diagnostics.py:45–62). v6 propose de distinguer les motifs d’attente sans exposer de chemins.
- 21 h 27–21 h 28, v13 confirme le GO avec réserves. Après arbitrage, le NO GO proposé par v4 n’est pas retenu. Les deux simulations illustrent la même limite du rapprochement sans démontrer une ambiguïté réelle de Git à entrées constantes. Le [protocole](../../../../guides/workflow.md#comparer-les-diagnostics-statiques) confie les cas douteux à la revue. La seule réserve est facultative, reproduire humainement le cas de deux contenus distincts également proches du fichier cible avec des gravités différentes. Si l’origine reste douteuse sur un cas réel, suspendre la décision concernée.

## Fiches et tâches

Aucune fiche ouverte, aucun correctif requis, aucune conversion ni nouvelle tâche. B01 correspond à 002, B02 à 003 et B03 à 004. Les quatre tâches sont terminées. Aucune relance. Contrôle du dossier depuis la racine avec `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/056/validation/20261223-212049-ada2f08/index.md --strict`. Code 0, ordre vide, prochain numéro 005.

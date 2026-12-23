# Validation 056 — NO GO

23 décembre 2026, audit sans correction de [la story entière](../../story.md) depuis .worktrees/056. Branche story/056-regressions, HEAD et base commune 524a1db2bf39d850a0605adcd72f505a7ff08095. [Plan 001](../../cycles/001/plan.json) sans politique, donc **strict**. Première édition, sans historique de validation à rapprocher.

- Cause stable : diagnostics.rename.ambiguous-source
- Cause stable : cycle.policy.duplicate-key
- Cause stable : inspection.jetbrains.unverified-project

Le classement peut masquer une aggravation. Une politique mal formée peut être acceptée. Une inspection complète reste indispensable. Les deux corrections sont autonomes. La consigne générale du suivi sur la pause avec tâches ouvertes est précisée ici selon dossier.md et l’arbitrage du coordinateur. Pour ce plan strict la collecte externe ne constitue pas la seule suite possible. Aucun lancement de correction ou de cycle.

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B01](B01.md) | P0 | À corriger | story_realisation | Aucune | Suspendre sur origine ambiguë |
| [B02](B02.md) | P1 | À corriger | story_realisation | Aucune | Refuser une politique dupliquée |
| [B03](B03.md) | P0 | Contrôle bloqué | fix_outillage | [B01](B01.md), [B02](B02.md) | Inspecter la version finale |

## Critères et couverture

| Critère | Risque et oracle | Preuve et décision |
| --- | --- | --- |
| C1 | Comparer le bon parent, les deux contenus et les métadonnées | tools/diagnostics.py:57-74,116-126, tools/test_diagnostics.py:67,93,106. Conforme aux scénarios local et combiné, refus du candidat sale en fusion |
| C2 | Une occurrence ancienne déplacée reste inchangée, le doublon faible et la hausse bloquent | Tests lignes 67,83,127,145 réussis. Échec B01 sur double origine et destination éditée |
| C3 | Recollecter après profil divergent ou rapport absent, suspendre si ambigu | Test ligne 106 et test_cycle.py:102, retour après preuve valide et PAUSE avec marqueur. L’index doit porter le signal. B01 manque le doute en amont |
| C4 | Conserver les anciens plans, activer regressions-v1 au prochain cycle, refuser une politique invalide | test_cycle.py:116-145, validation, tâches, livraison, qa_statique et guide alignés sur le cas nominal. B02 hors des tests actuels |

Les reprises de r0 sont couvertes par les tests de version inconnue et de déplacement non suivi édité. Les cas B01 et B02 sont distincts. Aucune clôture. Les tests à ajouter figurent dans les fiches.

## Revue de conception

Le classement (tools/diagnostics.py:137) est distinct de la collecte et indépendant de Git. Les niveaux sont centralisés dans LEVELS. Aucune implémentation interchangeable à évaluer. L’interface à deux groupes suppose des defaultdict pour les clés absentes. Le guide et les profils délèguent le classement au script. La validation JSON des rapports rejette les clés dupliquées, celle des plans diverge (B02). Garder un lecteur de plan commun aux deux actions. La complexité utile se concentre sur les deux voies de renommage (B01). Aucune abstraction anticipée. Aucun changement de contrat applicatif.

## Contrôles et diagnostics

État 524a1db local après r0. Depuis la racine, [reçu r0 et confirmation r1](../../cycles/001/task-001.md), [dernière collecte](../../cycles/001/inspection.md). Les quatre SHA-256 relus par Get-FileHash correspondent exactement au second tableau. Premiers relevés écartés. Les suites sont réutilisées sur les mêmes sources.

| Outil / profil | Commande ou méthode et périmètre | Code | Erreurs / avertissements | État |
| --- | --- | --- | --- | --- |
| Python 3.13.7 | python -B tools/workflow.py | 0 | 0 signalée / aucun signalé | 19 skills, 37 profils |
| unittest outils | python -B -m unittest discover -s tools | 0 | 0 / inconnus | 10 tests |
| unittest cycle | python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 | 0 / inconnus | 15 tests |
| Python 3.13.7 | python -B -W always, compile en mémoire des quatre scripts et tests | 0 | 0 / 0 observé | Syntaxe valide |
| Git 2.45.1.windows.1 | git diff --check | 0 | 0 / 0 | Fichiers suivis |
| JetBrains version inconnue, Project Default attendu | get_file_problems errorsOnly=false sur les quatre chemins | sans objet | 0 renvoyé, total réel inconnu y compris alertes faibles | B03 bloqué |

Les changements Python utilisent l’anglais, les chaînes françaises du protocole et les libellés existants sont conservés. UI non applicable. Aucun impact Java, web, HTTP, base ou packaging. Gradle, Checkstyle, npm, Playwright et services exclus. Ruff, mypy et Pyright absents du PATH, aucun résultat de lint ou typage déduit. Aucune interaction avec l’IDE pendant cet audit.

## Exigences non fonctionnelles

| Objectif | Mesure et limite | Décision |
| --- | --- | --- |
| Trois passages locaux sans erreur de classement | r0, trois séries synthétiques consécutives, 25 tests au vert à chaque passage. Cas complémentaire B01 en échec | Non satisfait |
| Confidentialité et intégrité | Assertions sur absence de données privées, identifiants calculés et anciens plans préservés. Pas de nouvelle dépendance. Revue des lectures locales et délais Git de 60 s par commande | Conforme dans les cas couverts, B02 pour plans altérés |
| Reprise et absence de relance | Refus de la reprise automatique après blocage explicite et reprise après preuve valide testés séparément | Couvert par composants, procédure humaine entre les deux |
| Coût exploratoire | Lecture du contenu local, mémoire proportionnelle aux chemins, aux rapports et au plus gros fichier. Durées r0 non consignées, mesures m0 obsolètes | Aucun seuil de temps imposé |

Améliorations de couverture à considérer avec B01, sans élargir les critères de sortie. Remplacer la permutation palindrome du test lignes 73-81 par une permutation effective, éprouver une variation uniquement non suivie et relier les deux scénarios de reprise. Surveiller les attentes répétées et faux classements par outil après activation.

## Traçabilité et mandats

[Registre de validation](missions.json) en complément du [registre de cycle](../../cycles/001/missions.json). Le 23 décembre à partir de 18 h 34, coordination r3 sur 524a1db local. Python, Git et PowerShell. Modèles et coût non relevés. Deux places enfants. Relecteurs en contexte vierge sans historique, aucun auteur produit parmi les validateurs.

- 18 h 34–36, v0 périmètre et v1 métier. Index Git vide, neuf modifications suivies, deux nouveaux scripts outils et quinze pièces de suivi initiales. Aucun changement étranger. Inclure les deux scripts non suivis dans toute livraison ultérieure. Les rapports locaux modifient eux-mêmes une future empreinte globale.
- 18 h 36–37, v2 régression et v3 architecture. Le plan dupliqué est rare car produit par édition externe, mais la mauvaise politique peut autoriser une décision. Priorité P1. Passes v4 robustesse, v5 sécurité et v6 performance reprises localement faute de places, sans indépendance supplémentaire. B01 par Git diff --no-index et injection des paires normalisées dans les fonctions, B02 en mémoire. Les lectures Git sont locales, les messages bruts exclus des résultats. Le protocole avant et après collecte reste nécessaire contre les modifications concurrentes.
- 18 h 37–39, v7 couverture, v8 statique et v10 non fonctionnel. v9 exécution consolidée localement depuis r0 et r1, sans relancer les mêmes suites. Pas de vague corrective. Aucune écriture des lecteurs. Seuls le registre, les trois guides synthétiques, l’index, les fiches et les prompts de validation relèvent de cet audit.
- 18 h 39–40, v11 traçabilité confirme C1 sous réserve des preuves réutilisées, reproduit B01, relève B02 et écarte les anciennes empreintes. Aucun cycle antérieur. v12 gouvernance confirme les onze chemins autorisés, la séparation auteur et revue, la reprise unique épuisée et les deux registres valides (python -B tools/workflow.py --missions suivi du chemin, sortie 0). Les registres ne garantissent pas l’isolation technique. Les deux avis signalent la nécessité d’une intervention externe pour B03, distinguée de la possibilité de traiter B01 et B02.
- Vers 18 h 41, v13 confirme NO GO, notamment la similarité R096 de beta prise isolément. Revue humaine de l’origine si le doute persiste et de la couverture IDE finale. Aucun envoi, commit ni changement de branche.

## Planification

La tâche 001 reste intacte pour revue globale ultérieure. Les constats spécifiques de cette édition complètent son mandat initial. Aucune exécution autorisée par les fiches.

Vers 18 h 41–43, v14 qa_planification en contexte neuf. Trois créations sans réemploi. B01 → 002 et B02 → 003 indépendantes, story_realisation puis qa_regression. B03 → 004 après 002 et 003, fix_outillage puis qa_statique, limitée à l’export fourni. Première correction disponible 002. Un seul auteur à la fois. Aucun contrat HTTP.

Contrôle initial sans conflit, prochain numéro 002. Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/056/validation/20261223-183414-524a1db/index.md --strict` retourne 0, ordre 002 003 004, prochain numéro 005. `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 056` retourne 0, ordre global 001 002 003 004, disponibles 001 002 003. Empreinte de 001 inchangée. Seuls les livrables d’audit et les trois prompts ont été ajoutés durant cette validation.

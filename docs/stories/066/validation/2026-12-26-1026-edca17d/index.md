# Story 066 - GO

Les deux alertes faibles ont disparu. La comparaison native couvre les trois nouveaux scripts et les suites totalisant 92 tests déclarés ont rendu le code 0. Cet avis concerne le contenu local examiné. Il ne vaut ni promotion ni qualification d’une livraison.

## Cible et méthode

26 décembre 2026, heure de Paris, depuis 10 h 17. Racine ., branche story/066-validation. HEAD, base et ancêtre commun edca17d8fe9391722547fd3491e795f0182eb00e. [Story](../../story.md), [plan](../../cycles/004/plan.json), [suivi](../../cycles/004/suivi.md), [stratégie](../../qualite.md), [protocole](../../non-fonctionnel.md).

`git merge-base edca17d HEAD`, `git diff --cached`, `git diff`, `git diff edca17d` et `git status --short --untracked-files=all` donnent un index vide, six modifications, une suppression et 59 fichiers non suivis avant publication locale. Préserver hors livraison cinq écarts .idea préexistants (.name, inspectionProfiles/Project_Default.xml, misc.xml, vcs.xml et suppression de db-forest-config.xml). Vérifier que les nouveaux fichiers sont inclus lors de la préparation du diff de livraison.

Les [revues précédentes](../2026-12-26-0037-edca17d/index.md) sur les trois consignes, le [guide](../../../../guides/validation-locale.md) et les scripts sont rapprochées des nouvelles preuves. Dans tools/, P désigne validation_plan.py, R validation_reservations.py et T test_validation_plan.py. SHA-256 locaux comparés aux reçus des cycles [002](../../cycles/002/task-002.md) et [004](../../cycles/004/task-003.md).

- P FAB8569B10ABA66B338C5E6DE50B18498661B33CF304036246BE8AEB495F8324
- R B07AF4CCBE25177F932D2C257F233E1FBF88850570BD0B43297DCF6533071A88
- T 8B9C6E9DDC3ABA82FF1FB6AB20A3425EB222E6F6D9D793076F8E0AAE15EF2683

| Critère | Résultat et cas limite | Preuve |
|---|---|---|
| C1 | Avant intervention, les prérequis manquants et travaux indépendants sont visibles. Un risque inconnu active neuf contrôles. | P180–207, T47–76 |
| C2 | Un bilan seul conserve les tests indépendants. Une dépendance modifiée ou inconnue invalide le réemploi concerné. | P52–86,186–207, T77–101 |
| C3 | Intégration après avis et tests rapides, finale après gel. Rapport partiel et révision périmée refusés. Une réservation unique, arrêt confirmé avant retour à A. | P209–223, R65–98, T102–130,215–357 |
| C4 | Cause inchangée entre séries, pause motivée. Nouvel élément soumis aux accords et au budget. | P89–107,209–214, T131–148 |
| C5 | Phases simultanées sans double compte, inconnues conservées et mesures séparées des simulations. | P110–165, T149–170,195–207 |
| C6 | Préparation, tâche et reprise prescrivent le plan local, un auteur par espace et la compatibilité des travaux. Aucune promotion ni mutation de la CI. | .agents/skills/story-quality-fr/SKILL.md L12,21, story-task-fr/SKILL.md L15, story-loop-fr/references/reprise.md L3, P238–261, T171–194,356–368 |

## Exécution et mesures

[Reçu de la tâche 003](../../cycles/004/task-003.md), Windows, Python 3.13.7 standard, depuis la racine. Preuves réutilisées sur les mêmes sources. L’élévation ciblée des tests du cycle après WinError 5 dans les répertoires temporaires ne s’étend pas à cet audit.

| Commande ou méthode | Code | Résultat |
|---|---|---|
| `python -B -m unittest discover -s tools -p test_validation_plan.py` | 0 | 22 en 6,385 puis 6,383 s, déjà inclus dans tools |
| `python -B -m unittest discover -s tools` | 0 | 72 en 82,197 s |
| `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` | 0 | 16 en 0,752 s |
| `python -B -m unittest discover -s .agents/skills/story-docs/scripts` | 0 | 4 en 0,902 s |
| `python -B tools/workflow.py --story 066` et `git diff --check` | 0 chacun | Structure conforme. Avis LF vers CRLF hors scripts corrigés |
| Parité en mémoire par r3 | inconnu | 160 combinaisons, mêmes résultats, exceptions et écritures |

Les reçus ne ventilent pas les tests ignorés ni le cache. UI non applicable. Aucun écran, parcours clavier ou pointeur, API, droit applicatif, stockage, module Java ni consommateur web touché. Aucun besoin de Gradle, Checkstyle, npm, packaging applicatif, Playwright, service ou charge partagée pour cette CLI locale.

| Seuil requis | Observation sur données synthétiques | Évaluation |
|---|---|---|
| N1, une réservation et aucun réemploi indu ni promotion | Sonde multiprocessus code 0, trois fichiers neufs, neuf refus sans écriture avant confirmation puis neuf paires concurrentes après arrêt simulé. Un démarrage par paire puis rattachement. | Conforme sous Windows. POSIX et arrêt réel hors preuve |
| N2, aucune relance sans progrès | T61–101,131–148, couverture complète ou refus en cas d’incertitude et pause en cas de récurrence | Conforme sur scénarios testés |
| N3, zéro écart sur horloge simulée | Union 12 ms dont 4 d’attente. Trois paires sans préchauffage, appels simulés 6 → 3. Calcul observé en ms 0,1368 → 0,2307, 0,1356 → 0,2228 et 0,1325 → 0,2221 | Conforme. Coût local en hausse, sans seuil de latence ni extrapolation à Jenkins |

## Diagnostics et fraîcheur

[Collecte native et revue de la tâche 002](../../cycles/004/task-002.md) sous `regressions-v1`. IntelliJ IU-263.9005.84, PythonCore et Pythonid 263.9005.84, SDK Temurin 25.0.5, démon Gradle 9.9.4 sur Java 25 attesté pour ce projet, indexation achevée. Inspect Code natif sur tools avec tests et Project Default dans les deux cas. Parmi 2 706 règles, seule Eslint diffère, hors Python. Les 118 règles Python partagent le SHA-256 df94860e1a2908b3116b31c1e9a88bc8a40dc2093efd1e876c2d7cfbd401c412.

| État | Périmètre XML | Code natif | Erreurs | Avertissements | Faibles | Typos |
|---|---|---|---|---|---|---|
| Référence master local edca17d | 17 scripts, export natif repris à référence inchangée | sans objet | 2 | 34 | 8 | 12 |
| Candidat edca17d et travail local | 20 scripts, nouvel export | sans objet | 2 | 34 | 8 | 12 |

56 occurrences communes sur tools. Les trois scripts absents de la référence ont aussi été inspectés en deux sélections explicites (2 puis 1 fichiers traités) sans diagnostic. Les décomptes de la comparaison limitée à ces scripts entiers sont distincts des totaux XML du répertoire.

| JetBrains | new | worsened | unchanged | improved | resolved |
|---|---|---|---|---|---|
| weak | 0 | 0 | 0 | 0 | 0 |
| warning | 0 | 0 | 0 | 0 | 0 |
| error | 0 | 0 | 0 | 0 | 0 |

À la racine, `python -B tools/diagnostics.py --target edca17d --snapshot` avant et après collecte, codes 0. Référence 267bf594345a045e92248f126b1f853485d4cf34e33591c655cc65a8fdd24795, candidat 27f1d3aa35a31264af5cafad77389d7f2d81f876ff75280517ff65456f1750bd. Avec les chemins locaux adaptés de la paire reference-python.json et candidate-python.json, `python -B tools/diagnostics.py --target edca17d reference-python.json candidate-python.json` puis `python -B tools/validation_summary.py --target edca17d --reports reference-python.json candidate-python.json`, codes 0, pass puis continue, promotion false. Rapport local build/validation/comparisons/3bbf6d257fbb984a5bce4236572bf666ee1ad005e2b152c9884c96e3f98f9e8c.json, complete true, new et worsened vides.

Cette paire précède les écritures de suivi et les renommages des tâches. La conclusion porte sur les scripts identiques couverts par la collecte. Renouveler la preuve sur toute nouvelle empreinte avant livraison. Le lecteur qa_statique a vérifié les huit paires XML, les descriptions de règles et les rapports JSON dans %TEMP%/iacockpit066-c004. Ce dossier de preuves 066 est référencé dans le reçu et son accès en lecture a été confirmé par le parent après signalement. Aucune relance de suite, inspection, service ou élévation pendant l’audit.

## Revue de conception

Le calcul P168–223, la CLI P238–261 et l’état local R35–98 séparent leurs responsabilités. Les tables de risques et périmètres facilitent l’extension. Le verrou offre le même contrat de contexte aux deux plateformes. R ne consomme que candidate et final_ready. P utilise le contrat de preuve #057 sans dépendre de la persistance des réservations. Une seule CLI pour les trois consignes, une seule préparation pour dix tests et aucune nouvelle abstraction. Code, commentaires et tests en anglais.

La comparaison avec build/066-ide/initial confirme que les décisions et écritures restent sous verrou. R44–50 exclut la coexistence de reserved et stop_required. Seul le résultat déjà construit est retourné après libération. Aucune modification du JSON, des codes CLI 0/2 ou de la migration prudente de v1 vers v2. Les refus préservent les octets. Vérifier la préparation explicite et addCleanup à chaque futur ajout de test. L’arrêt réel et la confiance dans les données restent à la charge du coordinateur dans un espace privé. Aucun nouveau droit, journal, réseau ou service.

Une réservation garde une lecture et au plus une écriture atomique. Pour n arrêts en attente, mémoire estimée O(n), tri O(n log n). La sonde T195–207 chronomètre le plan seul. Suivre la taille de l’état, le p95 d’attente du verrou et les refus sans divulguer les données. L’attente POSIX sans borne et les erreurs génériques sont antérieures au cycle. Hors critères de cette reprise, envisager de simuler une réponse perdue après écriture ou un échec du remplacement atomique.

## Rapprochement des constats

- [B01](../2026-12-25-2321-edca17d/B01.md), validation.reservation.lost-stop, tâche 001 terminée. Résolution du [cycle 002](../../cycles/002/task-001.md) confirmée par les tests de retour A → B → A et la sonde concurrente du cycle 004.
- [I01](../2026-12-26-0037-edca17d/I01.md), validation.inspection.missing-comparison, tâche 002 après 001 et 003. Les méthodes hétérogènes des audits précédents sont remplacées par une paire native comparable sur le périmètre Python, avec contrôle explicite des fichiers silencieux. Les deux alertes PyInconsistentReturnsInspection et PyPep8NamingInspection corrigées dans 003 ne figurent plus sur les scripts. Les preuves du cycle 004 lèvent le blocage local.

## Revues

[Registre](../../cycles/004/missions.json). Coordinateur v4, lecteurs v4- suivis du rôle sans qa_, contextes neufs sans historique, deux places, quatre minutes maximum par lecteur. Heures locales approximatives. Lecture Git et PowerShell sur pièces. Aucun fichier modifié par les lecteurs. Seuls le registre et cet index sont écrits par v4. Coûts et modèles individuels non relevés.

| Vague et horaire | Profils | Avis |
|---|---|---|
| 1, 10 h 18–19 | qa_perimetre, qa_metier | Sept fichiers produit et six critères, UI exclue |
| 2, 10 h 19–21 | qa_architecture, qa_regression, qa_robustesse, qa_securite, qa_performance | Incidence des deux changements sur C3 examinée, pas de régression identifiée |
| 3, 10 h 21–22 | qa_couverture | T215–357, dix préparations et nettoyages indépendants, assertions conservées |
| 4, 10 h 22–24 | qa_statique, qa_execution, qa_nonfunctional | I01 levé sur la paire, 92 tests déclarés. Précisions sur les oracles N2 et N3 ci-dessous |
| 5 | Sans objet | Audit sans corrections |
| 6, depuis 10 h 24 | qa_trace, qa_governance, qa_synthese | Rapprochement des causes, mandat puis arbitrage indépendant |

Les seuls reçus 004 ne détaillent pas les oracles N2 et N3. Le rapprochement avec les assertions inchangées de la [matrice précédente](../2026-12-26-0037-edca17d/index.md) et les 22 tests ciblés du cycle 004 les complète. T131–148 exige zéro travail parallèle sur récurrence sans progrès, la reprise sur nouveauté puis la pause à sa répétition. T149–169 exige exactement 12 et 4 ms pour les unions et refuse les attentes hors phase. Conserver à l’avenir les sorties unittest détaillées.

qa_trace confirme la concordance des empreintes des scripts et du rapport et la continuité de la couverture entre les cycles 002 à 004. Les modifications de suivi entrent dans le calcul global de tools/diagnostics.py L49–73. La preuve locale ne qualifie donc pas cette nouvelle empreinte globale.

qa_governance confirme la séparation des missions a3/i3/r3 et a2/i2/r2, ainsi que l’[accord après 003](../../cycles/003/transmis.md). Aucun écart de mandat établi. Durées individuelles incomplètes, isolation effective et chronologie de chaque vérification non vérifiables sur les seuls reçus. Aucun coût facturé documenté. Registre contrôlé à l’enregistrement des missions et avant verdict par `python -B tools/workflow.py --missions docs/stories/066/cycles/004/missions.json`, code 0. Index Git vide et empreintes des fichiers locaux présents inchangées pendant les revues hors registre.

qa_synthese recommande GO local. v4 confirme le verdict à 10 h 26 pour les changements produit examinés. La revue humaine devra préserver les cinq écarts IDE, contrôler le diff de livraison et renouveler la comparaison sur le candidat final.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucune fiche ouverte. Les tâches 001, 003 puis 002 sont terminées. Aucune conversion, création ou réutilisation de tâche et aucune première tâche disponible. Aucune correction, nouvelle boucle ou publication externe.

Contrôle documentaire à la racine par `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/066/validation/2026-12-26-1026-edca17d/index.md` puis avec `--strict`, codes 0. Ordre vide, 004 est le prochain numéro libre. Contrôle du registre avec `--story 066`, code 0.

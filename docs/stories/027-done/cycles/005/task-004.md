# 004 — comparaison locale après les corrections

Le 25 décembre, 21h11–21h20. Missions d5 pour analyse et coordinateur pour les exécutions. Deux copies privées contrôlées par objet Git et contenu, racine .worktrees/027. `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` identique avant et après. Référence 1630 fichiers 07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347, candidat local 1735 fichiers 61414e1304ca21aeb0c5e76d6cf48784a6fa2bd8cd6a8579c32120632d106f8c. Les huit ajouts CI non suivis sont inclus. Les documents rédigés après la collecte changent l’empreinte, ne pas réutiliser ces rapports.

## Exécutions

Deux conteneurs hors réseau en série, 4 CPU, 8 Gio et 10 Gio temporaires, 47,26 et 46,18 s. Gradle 9.9.4 compileJava compileTestJava checkstyleMain checkstyleTest verifyModules verifyRunnerStage, tsc --noEmit --listFiles, eslint . au format JSON et Vite. Contrôle supplémentaire de ci/runner/release.test.ts projeté dans les tests web pour typage et lint, codes 0. Exports originaux et deux JSON par outil hors dépôt. Python 3.13.7, même cible SHA complet pour `python -B tools/diagnostics.py --target <sha> <ref> <can>` puis `python -B tools/validation_summary.py --target <sha> --full` avec une option --reports par paire.

| Outil | Référence | Candidat | Code |
|---|---|---|---|
| javac 25.0.5.1 | 68/68 | 68/68 | 0 |
| Checkstyle 10.26.1 | 68/68 | 68/68 | 0 |
| TypeScript 5.9.3 | 39/39 | 39/39 | 0 |
| ESLint 10.17.0 | 27/27 | 27/27 | 0 |
| IntelliJ IU-263.9005.84 | 444/460 | 467/483 | 2 |

Quatre premières paires sans diagnostic, zéro dans les cinq classes pour chaque gravité, synthèse partielle 0. Cinq paires, code 2, pending, wait, 4 appels, 0 réemploi, 1 attente, aucun jeton ni promotion. Test de couverture incomplète confirmé sur les copies. Pas de diagnostic officiel classé par IntelliJ.

## Couverture et tri exploratoire

npm ci hors ligne sans scripts, inspect.bat sur les racines entières avec .idea/inspectionProfiles/Project_Default.xml et caches séparés, SDK temurin-25, codes 0 et fin Done pour chaque côté. Sources inchangées après export. Aucune équivalence démontrée pour plugins, fin d’indexation et chemins sans ligne Analyzing code in. Même liste que [004 précédent](../004/task-004.md), chemins inchangés.

- Métadonnées .idea, db-forest-config.xml, gradle.xml, inspectionProfiles/Project_Default.xml, jpa.xml, misc.xml, sqlDataSources.xml, sqldialects.xml et vcs.xml. Leur chargement ne prouve pas une inspection.
- gradle/cycle.init.gradle.kts et invalid-conventions.init.gradle.kts, scripts duplicated-method-bodies.kts et solid-structure.kts sous .agents et ia dans skills/solid-review/scripts. Le traitement par nom seul des scripts hors modules ne lève pas les ambiguïtés.
- web/package-lock.json, verrou généré, cause précise non établie. web/tests/OutageAuthorizationService.java hors racines Java, utilisé dans l’image par web/scripts/validate-ui.ps1.

Pour les niveaux reconnus, tri par chemin, règle, empreinte du symbole et du contexte. Dans l’ordre faible, avertissement, erreur, unchanged 141/126/20, resolved 1/1/0, new 104/25/12, worsened et improved 0/0/0. Résultats provisoires. Sur le périmètre requis GRAMMAR_ERROR 21 puis 20 et STYLE_SUGGESTION 1 puis 1 non classés. Signal Grazie historique release.test.ts:81 non retrouvé cette fois. Pas de déclassement automatique.

Les erreurs SqlResolveInspection de ci/ passent de 14 à 26, toutes en PostgreSQL selon le XML. .idea/sqldialects.xml fixe le dialecte du projet et sqlDataSources.xml vise Flyway. Le registre ouvre SQLite. Examiner les tables attempts, control et automatic dans ci/registry.py aux lignes 28, 47, 76 à 78 et 80, les migrations de ci/test_ci.py 254, 255, 257 et ci/test_broker.py 2195, 2196, 2198. Un doublon sur test_ci.py:75 dans la référence historique explique le delta antérieur de 11. Le désaccord du modèle ne suffit pas pour ignorer ces erreurs.

Huit avertissements de typage supplémentaires à examiner dans qualify_probe, test_build et test_cluster. Sept avertissements supplémentaires de variable potentiellement non affectée dans qualification_metrics.py 168, 171, 172, promotion.py 137, 140, evidence.py 385 et test_broker.py 523. Vérifier notamment les valeurs définies dans des boucles puis lues en sortie. Ne modifier aucun seuil. Le mandat de vérification ne permet pas de corriger les sources. Ces mesures locales ne qualifient pas un paquet combiné.

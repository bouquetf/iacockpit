# Story 030, audit complet du cycle 002 — GO

Les trois critères sont satisfaits. B01 levé, aucune fiche ouverte ni tâche à convertir. Les neuf faux positifs orthographiques acceptés ne modifient aucun seuil pour les autres diagnostics.

23 décembre 2026, Windows, .worktrees/030, story/030-gradle. [Story entière](../../story.md), [001](../../story/task-001-done.md), [002](../../story/task-002-done.md). Base commune et HEAD bd9d74e4843a5365c98c94d8c71466f73cd39546 avec incrément local. Le [socle Java 25](../../java25/recu.md) remplace les anciennes instructions Java 21 et le SHA historique de la [grille](../../cycles/002/qualite.md). Le témoin c944e80 ne diffère de la base que pour la CI et les reçus de #025.

Index Git vide. Cinq modifications techniques, deux suppressions, six ajouts non suivis, story et pièces de travail. Préserver séparément les cinq écarts .idea. Git diff --check sans erreur, notifications de conversion LF/CRLF Dockerfile et build.gradle.kts. Empreinte du diff PowerShell via git hash-object --stdin 49112ea2afea6a8d79b9f98946392b6cda1fa698 et [douze SHA-256](../../java25/empreintes.json) vérifiés. Inclure les nouveaux fichiers avec les suppressions à la livraison.

## Critères et résultats

| Critère | Risque et résultat attendu | Preuve |
|---|---|---|
| C1 | Conventions Java 25 communes, aucun cycle | settings.gradle.kts:1-2, build.gradle.kts:9-44,97-153. Racine Quarkus et :foundation compilées. verifyModules accepte le graphe, refuse le retour et le retrait de -Werror. |
| C2 | Zéro dérive API, migrations et paquet web | build.gradle.kts:69-91, installWeb puis buildWeb, Sync et processResources. tools/verify_modules.py:39-74 compare le JSON OpenAPI et huit fichiers identiques dans les JAR applicatifs et détecte une ressource absente sur copie. Pas de comparaison binaire intégrale. |
| C3 | Deux services sur base neuve, aucune perte après reprise | Dockerfile:1-16 et compose.yaml:1-34, installation dans l’image sans build local, node_modules ni dist du poste. Voir G-1. Export propre du candidat vérifié ci-dessous, aucun clone Git publié. |

## Risques et mesures

[Protocole](../../cycles/002/non-fonctionnel.md). Journaux locaux sous build/validation/g1-002. Mesures du coordinateur, code 0.

| Risque | Méthode et résultat |
|---|---|
| G-1 disponibilité et reprise | compose.log et restart.json. Projet isolé iac030-8880755d8791, IACOCKPIT_PORT=18030 sur loopback, volume neuf. Docker Compose up -d --build --wait en 106,334 s, santé UP. POST /api/v1/projects puis /api/v1/actions lié, clés distinctes et données synthétiques, GET par UUID. stop puis up -d --wait --no-build en 21,190 s. Relire les deux objets et comparer aux GET initiaux. Données identiques, UUID et rattachement conservés. app et db seuls et sains. down --volumes --rmi local, ps vide. Le JSON conserve le résultat agrégé, sans corps HTTP. |
| G-1 sur export propre | Réserve d’exécution levée. git archive bd9d74e sans .idea avec les cinq modifications, six ajouts et deux retraits. Vérification indépendante des onze empreintes et des deux absences. Même scénario sur iac030-58bcbe6d9912, loopback 18030, démarrage avec build en 115,096 s et reprise en 20,878 s. Deux services sains, santé UP, mêmes objets et lien, retrait et ps -aq vide, code 0. Preuves ../../tmp/verify030-baf93355/build/validation/g1-002/{compose.log,restart.json} depuis le worktree. |
| Performance exploratoire | durations.txt et build0.log à build3.log, QUARKUS_HTTP_TEST_PORT=0. Première passe 54,092 s puis trois builds successifs cache actif 31,320 / 7,394 / 7,232 s, étendue 24,088 s. Aucun seuil de durée. Suivre temps de construction et santé des services. |
| Sécurité et robustesse | Contrôle d’identité et des droits inchangé, tests ProjectResourceTest de refus 403 et rejeu. Aucun secret manifeste dans les journaux examinés. Verrou npm inchangé, trois scripts d’installation déclarés, exécuter les builds avec privilèges limités. Aucun changement de transaction. |
| Compatibilité supplémentaire | À 01 h 18, le coordinateur a remplacé le seul paquet c944e80 par le candidat sur un volume synthétique iac030-2fb2c554f621. Projet, action et lien inchangés. npm run verify:api sur copie bd9d74e et API démarrée puis git diff --exit-code, codes 0. Assertion brute status --porcelain en échec sur fins de ligne, 35 fichiers identiques après normalisation CRLF contrôlés via git show, aucun ajout. Pile retirée, journaux ../../tmp/iac030-2fb2c554f621/{compose,verify}.log depuis le worktree. |

## Non-régression UI

Une passe powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, code 0, Playwright 1.66.1 Chromium sur pile isolée retirée, 39/39 en 28,921 s, aucun ignoré, instable ou inattendu. build/validation/java25/ui.log et build/validation/iac-ui-a97b5db9cf50 avec results.json, html/index.html et 39 trace.zip. Références inchangées.

| État et gestes | Attendu et observé | Statut |
|---|---|---|
| Liste vide simulée, 320, 390, 768 et 1440 px | Captures conformes | Vérifié |
| Projet, Tab et Entrée puis changement à 390 × 844 au clavier et au pointeur | Sélection active et brouillons isolés, UUID persistants après rechargement sur stockage réel | Vérifié |
| Édition et liaison à 320 px au clavier avec interceptions | Retour du focus et absence de défilement horizontal, reprise possible | Vérifié |

Aucun écart observé. Six pièces axe (empty deux fois, details, link, refused, linked), zéro violation et zéro contrôle incomplet. Revues manuelles UI spécialisées non applicables, aucun changement de parcours, contrat, données visibles ou actifs. Zoom et lecteur d’écran non évalués. Aucune certification WCAG.

## Conception

ADR 001 respectée. Les blobs 997473e8 et 3f9c8c28 de Actor et ActorProvider conservent leurs packages. Responsabilités séparées entre contrat autonome et LocalActorProvider CDI dans l’application. Les consommateurs projet, action, audit et passerelle dépendent de l’interface à une méthode. Le double de ActionServiceTest:35 illustre la substitution et l’extension sans modifier les consommateurs. Aucun couplage retour de foundation. Conventions partagées, installation npm centralisée, cible Sync dédiée, aucune règle métier dupliquée ou abstraction spéculative. Changements exécutables et commentaires en anglais. Aucun test modifié ni message de commit à examiner.

## Diagnostics et commandes

Même candidat local, depuis la racine sauf mention web. Réutilisation des preuves concordantes sans démarrage supplémentaire. Codes d’échec attendus séparés des diagnostics.

| Outil et méthode | Code | Erreurs / avertissements projet | Statut et preuve |
|---|---|---|---|
| Temurin 25.0.5.1, Gradle 9.9.4, .\gradlew.bat build --warning-mode all --console plain | 0 × 4 | 0 / 0 | build0.log, compilation Java et tests compilés à jour, test exécuté, verifyModules, Vite 7.3.8 et quarkusBuild. Caches actifs, 10 tâches exécutées sur 23 au premier passage. |
| verifyModules avec -I gradle/cycle.init.gradle.kts puis -I gradle/invalid-conventions.init.gradle.kts | 1 et 1 | refus attendus | [Reçu Java 25](../../java25/recu.md), journaux bruts des injections non retrouvés |
| python -B tools/verify_modules.py build/validation/java25/reference-c944e80 --self-test | 0 | 0 / 0 | Reçu et comparaison indépendante du contrat et des quatre migrations et quatre actifs web |
| web, npm.cmd test, Vitest 4.1.12 | succès | 0 / 0 | build/validation/java25/vitest.log, 76 sur 76 dans neuf fichiers |
| Checkstyle 10.26.1, javac -Xlint:all -Werror, compileJava, compileTestJava, checkstyleMain et checkstyleTest via build | 0 | 0 / 0 | XML build/reports/checkstyle/{main,test}.xml 37 + 18 fichiers et foundation/build/reports/checkstyle/main.xml 2 fichiers, test foundation sans source. build/validation/java25/docker-gradlecheck.log confirme installation npm ci de 452 paquets, Node 22.20.0 et npm 10.9.3 dans l’image, build -x test. Notification de version npm externe. |
| npm.cmd --prefix web run check puis run lint, TS 5.9.3 et ESLint 10.17.0 | 0 et 0 | 0 / 0 | Console statique302, seuil ESLint zéro |
| JUnit via build, 13 XML dans build/test-results/test | 0 | 0 / 0 | 99 réussis, aucune omission. Pas de sources integrationTest. Trois autres passages test UP-TO-DATE. 63 classes version 69 dont 43 de production, Actor et ActorProvider seulement dans le JAR foundation. |
| IntelliJ IU-263.9005.84 Project Default, Inspect Code | graphique | 0 / 0 dont zéro faible dans l’incrément | [Relevé de 25 XML](../../cycles/002/inspection2.json) et [confirmation de portée](../../cycles/002/task-002.md) |

Notifications externes du lanceur Gradle native-platform (accès natif) et de la JVM sur le partage de classes en test. Aucun changement de règle.

## Réexamen de B01

[B01](../2026-12-22-1622-8661456/B01.md), cause quality.jetbrains.worktree-outside-content-roots, tâche 002 terminée, résolue par export complet après synchronisation Gradle JDK 25 et validation indépendante rev302. Les 25 empreintes XML de ../../tmp/analyse/inspection2 concordent. Analyse de 01 h 05 min 24 s à 01 h 06 min 01 s. Projet entier .worktrees/030 avec foundation confirmé par l’opérateur. Le connecteur cible encore une autre racine. Les XML ne listent pas les fichiers sans diagnostic ni une règle dédiée à .dockerignore. Plugins Java, Kotlin, Gradle, Docker, YAML et Python. Les quatre avertissements faibles de l’export initial ont disparu. Seuls neuf TYPO SpellCheckingInspection explicitement acceptés pour #030 sur iacockpit, IACOCKPIT et isready, compose.yaml:5,6,7,11 (deux),19,22,23 et settings.gradle.kts:1. L’export global comporte hors incrément 2 erreurs, 739 avertissements et 75 avertissements faibles. Aucun aval général sur ces autres fichiers.

## Reçu et suites

[Mandats du cycle 002](../../cycles/002/missions.json) contrôlés par python tools/workflow.py --missions docs/stories/030/cycles/002/missions.json avant les lancements et le verdict. Tous les rôles qa_ suivants ont travaillé en contextes neufs, sans substitution. Durées approximatives locales, modèles et coûts non relevés. Coordination audit302 depuis 01 h 13, budget de 35 minutes. Aucun changement de produit, test, référence, branche ou index Git. Seuls le registre et le dossier de validation sont écrits par la coordination d’audit.

| Heure | Mission et méthode | Résultat |
|---|---|---|
| 01 h 13–14 | perimetre302 et metier302, Git, story et tâches | Carte et C1–C3 ci-dessus |
| 01 h 14–18 | architecture302, regression302, robustesse302, securite302, performance302, diff, rapports et comparaison indépendante | Aucun défaut démontré |
| 01 h 18–19 | couverture302, lecture des assertions | Matrice ci-dessus, distinguer recharge et redémarrage |
| 01 h 19–22 | statique302, execution302, nonfunctional302, contrôles web, XML, JAR, journaux | Statique favorable, G-1 conforme. Demande de corroboration sur export propre par execution302 |
| 01 h 22–23 | governance302, mandats et Git | Aucune action hors mandat constatée. Séparation auteur et relecteurs, durée individuelle et vérification avant lancement déclaratives. Appels externes et coûts des autres missions non vérifiables. |
| 01 h 24–26 | trace302, empreintes, contrôles et deux cycles | Avis favorable, B01 levé et preuves de reprise corroborées. Totaux 99/76/39 inchangés depuis le cycle 001. |
| 01 h 26–27 | synthese302, revue indépendante du dossier | GO confirmé par la coordination à 01 h 27, environ 14 minutes depuis le début de l’audit. |

Aucune vague de correction. [Audit précédent](../2026-12-22-1622-8661456/index.md) rapproché de la tâche 002 sans récurrence. Pas de nouvelle planification, création, réemploi ou dépendance. Aucune commande de reprise applicable.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

À la livraison, vérifier le guide des commandes racine, le ciblage de foundation et les chemins Docker. Conserver les preuves locales, surveiller la durée de buildWeb et la disponibilité Compose. Hors exigences, envisager des tests négatifs sur une migration et le JSON altérés séparément, ainsi que l’interruption de npm ci sur copie jetable. Aucun test de crash ni de charge. Décision d’intégration réservée à l’équipe.

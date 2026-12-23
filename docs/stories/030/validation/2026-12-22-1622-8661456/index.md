# Story 030, audit complet — NO GO

22 décembre 2026, Windows, worktree .worktrees/030, story/030-gradle. Base commune et HEAD 8661456772fb0cf324223c83443c0154e36165ee. [Story](../../story.md), [tâche réalisée](../../story/task-001-done.md), [protocole](../../non-fonctionnel.md). Première validation, aucune récurrence connue. Inspection JetBrains obligatoire indisponible. Aucun défaut fonctionnel établi.

- Cause stable : quality.jetbrains.worktree-outside-content-roots
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P0 | contrôle bloqué | fix_outillage | — | Obtenir les diagnostics complets de la révision |

## Matrice finale et avis de traçabilité

| Critère et risque | Cas et oracle | Résultat et preuve |
|---|---|---|
| C1, dérive des conventions ou cycle | projects, verifyModules, scripts négatifs, lecture des JAR | Racine iacockpit et :foundation. Cycle racine → foundation → racine et retrait de -Werror refusés. jar tf dans build/quarkus-app confirme Actor et ActorProvider seulement dans lib/main/org.jaalon.foundation-1.0-SNAPSHOT.jar et LocalActorProvider dans app/iacockpit-1.0-SNAPSHOT.jar. |
| C2, perte d’API ou de ressources | Comparer au témoin 8661456 produit avant extraction, puis retirer un actif sur copie | JSON OpenAPI égal, huit fichiers web et migrations identiques octet par octet. CSS absent détecté. Portée du comparateur limitée aux JAR applicatifs et au JSON. [Origine du témoin](../../cycles/001/suivi.md). |
| C3, perte après reprise | [Scénario HTTP automatisé G-1](G1.md) sur volume neuf, arrêt et reprise des deux services | Deux services sains, mêmes UUID, nom, titre et rattachement après reprise. Docker construit sans build local, ressources générées ni node_modules dans le contexte. Travail local avec nouveaux fichiers, pas de clone Git publié. |
| Qualité transversale | Aucun diagnostic y compris avertissement faible | B01 empêche la décision favorable malgré les suites vertes. |

Index Git vide, cinq modifications suivies, deux suppressions, sept nouveaux fichiers techniques et treize documents de préparation au départ. git diff --check réussi. Empreinte du diff suivi via pipeline PowerShell git diff 8661456 puis git hash-object --stdin identique avant et après (f8b44005), sept empreintes des nouveaux fichiers techniques identiques. Inclure ces fichiers lors d’une livraison ultérieure. Aucun changement étranger détecté.

## Commandes et diagnostics

Révision locale ci-dessus pour chaque ligne. Depuis la racine sauf mention web. Journaux locaux sous out/audit030. Codes 1 attendus pour les deux injections, évaluées séparément des diagnostics.

| Outil, commande ou méthode | Code | Erreurs / avertissements | Preuve |
|---|---|---|---|
| Gradle 9.9.4, Temurin 21.0.13.1, .\gradlew.bat clean projects compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --continue --warning-mode all | 0 | 0 / 0 | static.log, 24 s, 18 tâches exécutées sur 20 |
| Checkstyle 10.26.1 inclus ci-dessus | 0 | 0 / 0 | build/reports/checkstyle/{main,test}.xml 37 et 18 fichiers, foundation/build/reports/checkstyle/main.xml 2 fichiers, test foundation sans source |
| .\gradlew.bat -I gradle/cycle.init.gradle.kts verifyModules puis même commande avec gradle/invalid-conventions.init.gradle.kts | 1 et 1 | refus attendus | cycle.log et invalid-conventions.log, Project dependency cycle et Invalid compiler settings for :foundation compileJava |
| web, Node 22.20.0, npm 10.9.3, npm.cmd run check et npm.cmd run lint | 0 et 0 | 0 / 0 | console, TS 5.9.3 src et tests, skipLibCheck, ESLint 10.17.0 seuil zéro, exclusions configurées dont client généré |
| web, npm.cmd test, Vitest 4.1.12 | 0 | 0 / 0 | vitest.log, 76 sur 76, 9 fichiers |
| .\gradlew.bat test --tests '*ActorProviderTest' puis .\gradlew.bat build --warning-mode all | 0 et 0 | 0 / 0 projet | target.log et build.log, 74 s pour build, 99 tests dans 13 XML build/test-results/test, aucun ignoré, dont les deux fournisseurs. PostgreSQL DevServices sans réemploi. Aucun jeu integrationTest distinct. Vite 7.3.8 via buildWeb. |
| python tools/verify_modules.py out/reference --self-test | 0 | 0 / 0 | 8 fichiers et index-D1rFHJcj.css manquant détecté |
| JetBrains Project Default, get_file_problems avec errorsOnly false | sans code | inconnus / inconnus | Fichier relatif introuvable et fichier absolu hors racines, voir B01 |

Notifications externes séparées des diagnostics produit. JVM signale le chargement dynamique Byte Buddy et la limite du partage de classes. npm indique une version disponible. Aucune règle neutralisée.

## Revue de conception

ADR 001 respectée. Les types d’identité conservent leurs packages et contenus (997473e et 3f9c8c2). La configuration reste dans le fournisseur Quarkus. L’interface à une méthode permet l’injection d’un double sans changer les consommateurs projet, action et passerelle. Dépendance vers foundation sans retour. Conventions partagées dans build.gradle.kts:7-36, installation npm unique et Sync sur ressources générées aux lignes 68-89. Aucune duplication métier, abstraction spéculative, modification de route, migration ou affaiblissement de test. Code et commentaires en anglais. Aucun message de commit à examiner.

Hors exigences actuelles, envisager un test supplémentaire si une tâche surcharge options.release indépendamment de l’extension Java. Aucune surcharge présente. Pérenniser éventuellement les contrôles de contenu des JAR et les copies altérées de migration et de contrat.

## Contrôles non fonctionnels et UI

| Domaine | Seuil, charge et mesure | Conclusion |
|---|---|---|
| G-1 disponibilité et reprise, Docker 29.9.2, Compose 5.6.1 | Installation propre dans l’image, npm ci 452 paquets, build 22 tâches exécutées. Un projet, une action, un redémarrage, zéro perte et aucun service supplémentaire. Config rendue 127.0.0.1 ports 8080 par défaut et 18030 en test | Code 0, volume, réseau, conteneurs et image locale retirés |
| Sécurité, robustesse et compatibilité | Contrats inchangés, DevServices jetable, tests Gateway, rejeu, concurrence, identité et refus, aucun secret observé dans les diagnostics Gradle | Pas de nouveau droit ni de requête métier ajoutée. Pas de charge sur une base existante. |
| Performance exploratoire | Après le build, trois .\gradlew.bat build en série chronométrés avec Stopwatch, 8,029 / 7,948 / 7,852 s, étendue 0,177 s | Codes 0, hot1.log à hot3.log. Cache actif, aucun seuil de performance. Surveiller durée du build et santé Compose. |
| Régression UI | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 une fois, Chromium Playwright 1.66.1, un worker, PostgreSQL temporaire, réseau interne | Code 0, 39/39 en 27 s, zéro ignoré, instable ou inattendu. Pile retirée. |

Sous build/validation/iac-ui-d6505f9148ea, results.json, html/index.html et 39 traces. Liste vide simulée comparée à 320, 390, 768 et 1440 px. Sur stockage réel, création et sélection du projet au clavier (Tab, Entrée, focus et aria-current), changement de projet à 390 × 844 au pointeur et clavier, relecture des UUID après rechargement. À 320 × 800, retour du focus après édition sur données simulées et liaison d’action au clavier avec liste de projets interceptée. Assertions réussies, aucune perte ni débordement constaté dans les scénarios. Six pièces axe (empty deux fois, details, link, refused, linked), zéro violation, zéro contrôle incomplet. Pas d’écart observé. Revue manuelle navigation et accessibilité hors impact, car aucun changement d’écran, donnée visible ou contrat et ressources identiques. Lecteur d’écran et zoom non vérifiés, aucune certification WCAG.

## Reçu des missions et gouvernance

[Registre](../../cycles/001/missions.json) vérifié avec python tools/workflow.py --missions docs/stories/030/cycles/001/missions.json avant les lancements et le verdict. Cycle 001. Auteur donné à 15 h 58 dans le reçu de tâche, suivi à 15 h 59, écart documentaire d’une minute à confirmer, sans chevauchement démontré avec la relecture. Modèles et coûts non relevés.

| Heure locale approximative | Missions et moyens | Avis |
|---|---|---|
| 16 h 08 à 16 h 09 | V1 qa_perimetre, qa_metier local, Git et story | Carte et critères C1 à C3 ci-dessus |
| 16 h 09 à 16 h 11 | V2 qa_architecture, passes locales qa_regression, qa_securite, qa_robustesse et qa_performance | Revue de conception et risques G-1 |
| 16 h 11 à 16 h 12 | V3 qa_couverture, lecture des assertions | Distinguer rechargement et redémarrage, contrôler les JAR |
| 16 h 12 à 16 h 19 | V4 qa_statique pour le web, Java local, qa_execution et qa_nonfunctional locaux | Build, tests, mesures et blocage IDE ci-dessus |
| 16 h 19 à 16 h 22 | V6 qa_trace local, qa_governance et qa_synthese | Preuves du même état produit. Gouvernance sans dépassement de périmètre constaté, pas de GO sans inspection |

Contextes vierges pour les délégations. Les passes locales pour saturation, dont les lancements refusés de qa_execution et qa_trace, ne constituent pas une seconde revue indépendante. Pas de vague 5. Coordination v030001 depuis 16 h 08, budget 45 min. Seules écritures de validation dans le registre, les rapports, les sorties de build et la tâche de contrôle. Aucun commit ni publication. Conserver les preuves, faire vérifier l’export par qa_statique avant toute intégration. Documentation de livraison différée.

## Conversion après verdict

De 16 h 22 à 16 h 24, qa_planification en contexte vierge a créé le seul prompt documentaire 002 pour B01, P0, sans dépendance, fix_outillage puis qa_statique. Aucun réemploi ni exemple HTTP. Première tâche du plan, bloquée en pratique par la couverture IDE externe. Aucun constat résolu. Contrôle strict et plan vérifiés après conversion. Durée totale environ 17 min. Le registre ne liste que les chemins produit, aucun pour cette planification.
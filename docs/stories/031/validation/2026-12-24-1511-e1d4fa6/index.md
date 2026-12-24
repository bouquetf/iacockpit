# Story 031, cycle 005 - GO avec réserves

Le 24 décembre 2026 dans ., branche story/031-gateway. Audit intégral de la [story](../../story.md) et des tâches 001 à 010. Le [plan 005](../../cycles/005/plan.json) fixe regressions-v1 pour le classement des diagnostics et remplace sur ce point le seuil initial de qualite.md.

## Périmètre et preuves

Base commune ea3d284024e95854b2528c796fabc70f80e22c11, HEAD e1d4fa6e09d31f6cd4582bfe653602234fef72be avec incrément local. git diff --cached vide. Sur 134 entrées initiales, git diff et git status --short --untracked-files=all distinguent 22 modifications, un retrait et 16 ajouts produit, 90 documents de suivi et 5 fichiers IDE locaux hors cible. git diff ea3d284 inclut aussi six fichiers déjà intégrés relatifs au workflow Git, hors story. Aucun changement de client généré. Code, tests et commentaires examinés en anglais.

Chemins de preuve relatifs à build/validation. Vérification SHA-256 indépendante des 170 entrées de 031-005b/sources.json sur disque et dans 031-005b/candidate. Dans 031-005/ui/candidate seul UpgradedMutationTest.java diffère, sans effet sur Chromium. Réemploi des exécutions du [suivi](../../cycles/005/suivi.md) à contenu et environnement identiques, sans relancer les suites ni l'IDE.

## Diagnostics

Les quatre rapports portent les mêmes empreintes de collecte, référence e9188b77c807e45a0e67c2748dfc554a3c4afab986575ac7ba800162549e6c92 et candidat fedeb9f183d6b855614f02feda2897d3ef6a847bc9b096d98a37b422f9f35b06. Les empreintes de revue 138df800 puis e6efe0f1 incluent des évolutions du suivi. Le registre et cet index le font encore évoluer. Aucun résultat réattribué. Métadonnées tool, version, profile et scope dans chaque rapport de tools/diagnostics.py --target ea3d284.

| Outil, méthode et rapport | Code | new | worsened | unchanged | improved | resolved |
|---|---|---|---|---|---|---|
| IDEA IU-263.9005.84 Inspect Code file:*.java Project Default Git, 031-005b/idea/java-result.txt | 0 | 0 | 0 | 50 | 0 | 2 |
| Checkstyle 10.26.1 main et test, 031-005b/idea/style-result.json | 0 | 0 | 0 | 0 | 0 | 0 |
| TypeScript 5.9.3 check, 031-005-web/tsc.json | 0 | 0 | 0 | 0 | 0 | 0 |
| ESLint 10.17.0 lint web, 031-005-web/eslint.json | 0 | 0 | 0 | 0 | 0 | 0 |

Tous pass. Aucune erreur ni alerte faible. Seul IDEA relève des avertissements, 52 puis 50 dont 14 ciblés. Voir 031-005-4/evidence.md, coverage.csv, reference.csv et candidate.csv pour 57 puis 68 sources Java, 38 chemins analysés et un retrait. Profil Git a8c3a0f7054049e799af13d895c5bce8be7562489f4be00a258a91726a2b81bd. Les huit contrôles hors sources Java Gradle reposent sur des entrées inchangées. Plugin PowerShell spécialisé non attesté. Premier export IDEA écarté pour erreur d'indexation, puis unused intermédiaire éliminé par la reprise de 010. Aucun changement du profil de référence.

## Exécutions et paquet

| Cible et commande | Résultat et preuve |
|---|---|
| Racine, powershell.exe -NoProfile -File build/validation/031-005b/run.ps1 puis compare.ps1 du même répertoire | Codes 0. JDK 25.0.5.1, Gradle 9.9.4. Sur copie, gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules puis npm.cmd --prefix web run check et lint, codes 0 en 35 s. Messages JVM d'accès natif et de partage de classes externes. |
| 031-005b/candidate, gradlew.bat test ciblé ActionResourceTest, *GatewayTest, FreshMutationTest et UpgradedMutationTest puis gradlew.bat build hors ligne | Codes 0. 93 en 37 s inclus dans 140 en 75 s, zéro erreur, échec ou omission. 8 tâches exécutées et 18 à jour, les tests des modules sont centralisés côté application. 031-005b/tests/commands.txt, targeted.csv, full.csv et full.log. |
| Même copie, schemaProbe puis UpgradedMutationTest --rerun | Codes 0, 12 tests. 031-005b/probe/commands.txt et [010](../../cycles/005/task-010.md). Quatre noms refusés sans connexion, pas de DROP après échec de création, témoin préservé sur PostgreSQL 17.12 puis arrêt du conteneur. |
| Racine, python -B build/validation/031-005-web/compare.py | Code 0, Node 22.20.0 hors ligne, dépendances verrouillées. 76 tests Vitest sur neuf fichiers en 4,59 s dans candidate.log. |
| Racine, exécution Python par runpy de 031-005b/contract.py sous build/validation | Code 0 au second assemblage avec web/dist omis au premier. Quarkus 3.40.2, santé, page et deux ressources, 40 entrées client OpenAPI identiques sur copie temporaire, contract2.log. |

## Conception, critères et contrôles non fonctionnels

| Critère et risque | Preuve et résultat |
|---|---|
| C1, dépendance inverse ou entité exposée | build.gradle.kts:145–151, GatewayBoundaryTest:24–55, GatewayPolicyTest:67–73. Dépendances application vers gateway puis foundation. ProjectService:51–60 implémente ProjectReferences, ActionService consomme le port. ProjectRef limite les données à l'identifiant et la révision. |
| C2, GW-01, droits divergents et fuite par alias | Access:30–51 et GatewayPolicy:10–24 fixent les opérations. GatewayTest et DefaultGatewayTest couvrent refus et alias inconnu. ActionResourceTest:351,682–707 vérifie les lectures cohérentes et le transfert, 404 vide sans ETag sur les deux accès masqués. Aucun appel de secours constaté. |
| C2, GW-02 et rejeu interdit | SecurityGateway:37–59, ReplayAssertions:18–77, ActionService:107–118 et tests Chromium. Refus explicite 403, panne 503 vide, réautorisation avant restitution. Aucun succès indu observé. |
| C3, CONC-01 sur PostgreSQL 17 neuf puis migré de V1.3.0 | MutationAssertions:62–141, FreshMutationTest et UpgradedMutationTest, dix courses synchronisées par état. Révision 7, PATCH 200 et lien 412 avec ETag 8. Un résultat, un audit, un événement, aucun lien. Rejeu identique sans doublon. Panne après flush sans résidu, reprise réussie. PATCH sans effet rejouable. |
| C3, migration et compatibilité | AuditService:19–32 impose la transaction. V1.4.0__mutation_events.sql ajoute l'unicité type, identité et révision. FlywayMigrationTest et UpgradedMutationTest:58–88 vérifient les données préservées, y compris réponses historiques en SQL. Pas de rejeu HTTP historique attesté. |
| Coût et supervision | ActionResourceTest vérifie deux requêtes pour 1, 10 et 100 liens en lecture. En mutation, surveiller les lectures par projet distinct, les 412, 503 et doublons. Latence exploratoire historique uniquement, voir [004](../2026-12-24-1431-ea3d284/index.md), dix préchauffages puis trois séries de cent GET, p95 entre 24,936 et 27,411 ms sur la base historique et 16,950 à 25,210 ms sur son candidat. Aucun seuil ni gain déduit pour 005. |

La politique pure sépare décision et adaptation HTTP. Ports étroits et substituables, liste fermée extensible par décision explicite. L'ancien contrat Java AuthorizationService devient gateway.policy.AuthorizationService avec Access, à adapter pour toute extension externe. Pas de généralisation supplémentaire nécessaire. Le contrôle propriétaire apparaît dans les deux services. La projection SQL Action.java:59–62 maintient la cohérence de lecture mais couple encore les schémas. Préserver cette propriété lors des extractions 032 et 033. Le partage de l'installation des espions entre classes de test est limité au test. Aucune divergence de politique démontrée.

## Parcours Chromium

Depuis 031-005/ui, powershell.exe -NoProfile -File candidate/web/scripts/validate-ui.ps1, code 0. ui.log:275–319, 41 succès en 30,3 s avec un seul worker, sans omission ni instabilité. Pile Compose isolée supprimée. Rapports sous candidate/build/validation/iac-ui-c5001ca2e656, results.json, html/index.html et 41 trace.zip. Depuis la racine, python -B build/validation/031-005b/idea/ui.py confirme les pièces et les deux séquences HTTP.

| Écran, état et saisie | Étapes et résultat vérifié | Preuve |
|---|---|---|
| Projet réel, panne à 320 et 1280 × 800, clavier | Edit Project, modifier Name puis Save Project en panne. 503 vide, alerte, brouillon et révision préservés. Réessai après rétablissement, 200, +1 et retour du focus sur Edit Project | gateway.test.ts:6–47, traces gateway-* |
| Projet simulé à 320 px, Tab et Entrée | Atteindre la commande, ouvrir, annuler, retrouver le bouton. Contour de 2 px et contraste au moins 4,5 | ui.test.ts:170–218, trace *54bf9 |
| Actions et liens, pointeur à 1280 et 390 px | Créer et actualiser deux fois, vérifier la persistance. Changer de projet, refuser puis accepter l'abandon, vérifier l'isolation du brouillon après resélection | workflow.test.ts et traces *13975 et *e6af5 |
| axe, vide simulé puis détail, liaison, refus simulé et succès | Six pièces, zéro violation et zéro contrôle incomplet | results.json, pièces *-axe |

Aucun obstacle reproduit. Les pressions ciblées ne démontrent ni la tabulation complète après erreur ni le focus immédiat après 503. En revue humaine complémentaire, examiner le focus non masqué, la panne au pointeur, les annonces vocales et le zoom à 200 %. Pas de certification WCAG ni de conclusion sur la restauration automatique de la sélection. Aucun écran ajouté.

## Rapprochement

Selon [004](../2026-12-24-1431-ea3d284/index.md), B01 et B03 à B05 étaient clos. Vitest, les courses, les sondes d'autorisation et la migration repassent. B06 [008](../../cycles/005/task-008.md), B07 [009](../../cycles/005/task-009.md) et B08 [010](../../cycles/005/task-010.md) sont résolus. Les cinq alertes unused et l'alerte CDI de 004 disparaissent, avec projection propriétaire, espions et résolution de la source toujours exercés. B02 [004](../../cycles/005/task-004.md) est levé sur le candidat complet. Ces six disparitions entre candidats sont distinctes des deux résolutions par rapport à la base Git.

## Avis indépendants et suivi

Le 24 décembre vers 15 h 05–15 h 11 CET, v031e sur e1d4fa6 avec incrément local. Deuxième tentative sur deux, une reprise de 010. [Registre](../../cycles/005/missions.json) vérifié avant les vagues et avant verdict par python -B tools/workflow.py --missions docs/stories/031/cycles/005/missions.json. Deux places disponibles, regroupements par contexte vierge avec reprise explicite des rôles selon les TOML. Modèles, coûts et appels externes non attestés. Outils de revue Git, PowerShell et Python, aucun rejeu applicatif.

- Vers 15 h 05–07, v05eperimetre puis navigation, architecture et performance. En parallèle v05emetier puis accessibilité, régression, sécurité et robustesse. Avis favorables sur les critères, vigilance sur le couplage SQL et le focus.
- Vers 15 h 07–09, v05ecouverture distinct confirme les oracles. Inverser le gagnant de la course serait un complément hors critères. v05estatique puis exécution et non fonctionnel confirment les rapports. Reprise navigation et accessibilité dans un contexte distinct sur les traces, sans obstacle confirmé.
- Vers 15 h 09–11, v05etrace confirme la fraîcheur et le rapprochement des causes. Couverture hors Java Gradle recoupée dans coverage.csv avec les journaux antérieurs, dont tsVerified.txt. v05egovernance confirme la séparation déclarée et ne constate aucun dépassement. Le registre ne prouve pas l'isolation effective.

v05esynthese recommande GO avec réserves, avis retenu. Les réserves sont exclusivement facultatives et concernent les vérifications humaines complémentaires de zoom et d'annonces vocales. Jenkins sur le futur commit relève de la livraison. Aucun écart produit ni contrôle requis bloqué. Aucune fiche ouverte, aucune tâche à créer ou à reprendre. Aucune nouvelle boucle.

Seules écritures de cet audit par v031e, registre et présent index. Index Git vide, cinq entrées IDE préexistantes inchangées dans le statut, passage attendu de 134 à 135 entrées après ajout de ce rapport. Aucun changement de code, test, IDE ou branche, aucun commit ni publication.

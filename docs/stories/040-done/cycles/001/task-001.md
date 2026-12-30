# Tâche 001 — Relations et exemples du brouillon

Base story/040 a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. [Plan](plan.json), [registre](missions.json), [chronologie](suivi.md), [matrice](../../qualite.md). Le candidat 834f08e0c7d28712ebeceaadfd95d7f5ba8e8613bf0aa137982fb9248f122ed9 désigne le manifeste de validation avant renommage, incluant la tâche et son exemple. Empreinte de l'application 5f4d9203c6273d7f703438cd408534ca0e3c4624647cceef75af7b793a56112c. Le snapshot des diagnostics inclut aussi le suivi au moment des mesures.

## Réalisation et avis

- story_realisation, 00 h 10 à 00 h 15 environ. ModelDraft, ModelDraftRequest, ModelDraftValidation et RelationExample dans modeling, ModelDraftResourceTest et ModelDraftValidationTest dans les tests racine, web/tests/e2e/model-relations.test.ts. Génération de web/src/generated depuis le schéma embarqué du paquet. Diff de contrat sous docs et models (DraftRelation, RelationDefinition, RelationExample, ModelDraft et ModelDraftRequest), index, base, README et inventaire FILES. Aucun changement de route, de configuration ni de table.
- Le serveur 039 n'interprétait pas les liens. Désormais le brouillon vérifie deux extrémités locales, compte les cibles par exemple de source, signale le chemin en erreur et restitue relations et exemples. API uniquement, aucun objet actif créé. Le format sans relations est conservé.
- Six erreurs de typage des fixtures corrigées pendant la réalisation avant relecture. Le premier schéma exporté ajoutait une adresse de serveur. Régénération avec META-INF/quarkus-generated-openapi-doc.JSON du JAR, adresse par défaut inchangée. Aucun correctif après relecture. Aucun dépassement de périmètre constaté.
- story_relecture, 00 h 16 à 00 h 17, contexte vierge distinct. Avis favorable après contrôles rapides. Résolution et validation séparées, noms et erreurs mutualisés, transaction et interfaces inchangées. Aucun affaiblissement de test constaté. qa_increment indépendant, 00 h 16 à 00 h 19. qa_execution assuré localement par le coordinateur dès 00 h 19. Modèles et coûts non exposés. Durées individuelles arrondies.

## Commandes et résultats

Racine du worktree, JDK 25.0.5.1. Rapports privés sous build/iac040. Gradle 9.9.4 avec .\gradlew.bat --no-daemon --offline --max-workers=2 --no-build-cache -x installWeb (npm ci déjà effectué). Aucune cible de développement. Deux workers Gradle, une base à la fois.

- Compilation auteur quarkusBuild compileTestJava, code 0 après reprise, author-build-retry.log. Génération par node scripts/generate-api.mjs depuis web avec OPENAPI_URL du serveur de schéma isolé, code 0. OpenAPI Generator 7.28.0.
- Rapide compileJava compileTestJava checkstyleMain checkstyleTest verifyModules quarkusBuild test --tests '*ModelDraftValidationTest' --tests '*ModelDraftBoundaryTest' --rerun-tasks, code 0, 73,5 s. 22 + 2 tests, 41 tâches exécutées. Voir quick1/gradle.log et quick1/xml. Huit rapports Checkstyle, 98 fichiers sans anomalie.
- Depuis web, npm.cmd run check et npm.cmd run lint, codes 0. Node 24.22.1, TypeScript 5.9.3 et ESLint 10.17.0. Le client généré est typé, exclu du lint par la configuration initiale. Copie isolée avec npm ci hors ligne et génération depuis le schéma embarqué, 81 fichiers identiques, web1/comparison.txt. Schéma SHA-256 b8bb1b2c7d9f0bc15185550ff20e851301681b93e2a77d7e351f57c046e61e73.
- Comparaison de la référence isolée et du candidat avec tools/diagnostics.py --snapshot et tools/validation_summary.py --target a9f96ce --policy errors-v1, quatre paires de rapports (javac, Checkstyle, tsc, ESLint), code 0, aucun diagnostic de source, quick1/summary.json. Avertissements externes Vert.x (28 également dans la référence), accès natif JVM, paquets répartis Quarkus et support bêta OpenAPI 3.1. IDE complet non mesuré, recommandé. Aucun changement de dépendance.
- Après accord, test --tests '*ModelDraftResourceTest' --tests '*DefaultGatewayTest', code 0 en 27,1 s. 11 + 22 tests sur PostgreSQL 17 éphémère, target1/xml. npm.cmd exec -- playwright test model-relations.test.ts --workers=1 --config <configuration temporaire iac040>, code 0. Un test API en 1,2 s sur le paquet et une base neuve, runtime1/results.json. Avertissement de couleur de console. Aucun marqueur synthetic-private-draft dans les rapports ni les journaux contrôlés.
- Finale réservée start, révision 4. Gradle --rerun-tasks build, code 0 en 90,3 s. 41 tâches exécutées, 26 suites et 217 tests réussis, aucune omission. Paquet build/quarkus-app/quarkus-run.jar et schéma embarqué identique. Depuis web, npm.cmd test, code 0 en 7,8 s, Vitest 4.1.12, 13 fichiers et 99 tests réussis. Voir final1/gradle.log, final1/xml et webfinal/vitest.log. Ne pas additionner les tests ciblés aux tests de la finale.

## Correspondance des preuves obligatoires

| Exigences | Attendu et observation |
|---|---|
| E-007 | C1 et C3, deux entretiens, 400 avec chemin et motif puis 201, GET 200, rejeu et 409, runtime1. |
| S-001, S-003, S-007 | C2, refus sur deux projets et recontrôle au rejeu, même erreur pour cible absente et extérieure. État inchangé, tests Resource et Boundary. |
| S-002, S-004 | C2, détails sans exemple en audit, absence de marqueur dans refus, journaux et rapports, création tracée une fois. Voir ModelDraftResourceTest et target1. |
| S-006 | Jeux synthétiques, ports dynamiques locaux, PostgreSQL sur tmpfs iac040-pg retiré après chaque utilisation. |
| R-001, R-004 | Échec simulé de la trace ou du contrôle des droits, 503 sans effet puis reprise à 201, interruptedCreationRollsBackAndCanBeRetried. |
| R-002, R-003 | Rejeu unique, 409 sur modification valide et 400 sur modification invalide, concurrence de deux requêtes. Ancienne empreinte calculée avec la structure 039 et comparée à celle persistée, aucune archive personnelle. |
| Q-001, Q-007 | Comparaisons ci-dessus et verifyModules réussis. |
| Q-006, Q-009 | Relecture indépendante et nouveaux tests sur les erreurs automatisables. Pas de correction produit issue d'une validation précédente. |
| W-001 à W-005 | Sources et exclusions documentées dans le protocole. Aucun nouveau seuil. Les preuves automatisées couvrent l'API, sans modification d'écran. |
| W-007 à W-009 | Ciblé puis finale réservée, preuves réutilisées sur les mêmes entrées. Aucun défaut antérieur avéré supplémentaire identifié. |

Clôture locale après vérification des empreintes et de l'absence de destinations concurrentes. [Prompt](../../story/task-001-done.md) et [exemple](../../story/task-001-examples-done.http). Le statut Git Windows inclut 67 autres fichiers régénérés sans diff de contenu par normalisation de fins de ligne. Aucune indexation.

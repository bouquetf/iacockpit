# Story 039, brouillons de domaine — NO GO

29 décembre 2026, 12 h 14, audit v1 du [cycle 001](../../cycles/001/suivi.md), politique errors-v1. Base commune et HEAD de story/039 sur 7700bd50af7a67611b3de50504ccb72feba6478d. Candidat local 79309a0efce3f7102de4acc49e50dae5ef403652ad9c2497f28aac5698fcdbb6. Premier index. Le build obligatoire échoue et la preuve de droits distincts reste partielle.

- Cause stable : api.inputproblem.schema-expectations
- Cause stable : db.upgrade.outdated-target
- Cause stable : modeling.isolation.distinct-rights-evidence

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | à corriger | fix_contrat | Aucune | Vérifier la compatibilité du schéma InputProblem |
| [B02](B02.md) | P1 | à corriger | fix_backend | Aucune | Valider la mise à niveau vers Flyway 1.6.0 |
| [B03](B03.md) | P1 | contrôle incomplet | fix_droits | Aucune | Démontrer l’isolation de deux projets aux droits distincts |

## Périmètre et méthode

[Story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification MOD-01](../../../../specification/specification.md) et [référentiel](../../../../specification/exigences-non-fonctionnelles.md). MOD-01 limité ici à la définition générique. Relations, publication et écrans générés relèvent des autres étapes.

Vague 1, Git sans staging, 18 fichiers suivis en diff effectif, bruit LF/CRLF distingué. Ajouts hors index inclus, module modeling, V1.6.0, tests Quarkus et unitaires, modèles et API générés, préparation et cycle. Changements associés dans Gradle, foundation, gateway, infrastructure, tests passerelle et normalisation web. Aucun changement étranger identifié. Passes locales distinctes selon les profils, places réservées par le parent. Vagues 2 et 3 de revue et couverture, vague 4 de vérification des preuves déjà exécutées, vague 5 exclue en audit, vague 6 avec avis indépendants t1/g1 puis synthèse locale. Aucune correction ni relance de la finale.

## Critères et couverture

Les trois critères relèvent de 001. Preuves dans build/test-results/test, notamment ModelDraftResourceTest et ModelDraftValidationTest, six succès chacun.

| Critère | Risque et résultat attendu | Observation et preuve |
|---|---|---|
| C1 | Projet autorisé, POST 201 puis GET 200, UUID et JSONB identiques, refus sans effet | ModelDraftResourceTest:91–154 et 178–193, succès, 404 croisé et refus simulés. B03 reste ouvert. |
| C2 | Quatre genres, options, obligation, erreurs indexées sans fuite | ModelDraftValidation et tests, ModelDraftResourceTest:156–175, 400 avec chemins name et options. Contrat partagé en échec B01. |
| C3 | Deux types inconnus sans reconstruction, aucun changement actif | E2E HTTP Quarkus avec noms aléatoires, projet et action comparés avant/après, succès. Mise à niveau historique non validée B02. |

## Contrôles non fonctionnels

| Exigence | Critère et tâche | Attendu, observation et preuve |
|---|---|---|
| NFR-S-001 | C1 001 | Refus sans mutation, snapshots identiques dans rechecksDraftAndProjectPermissionsEvenForReplays. |
| NFR-S-002 | C2 001 | Zéro marqueur après succès et refus dans journal final et XML selon t1, audit_log et réponse 400 vérifiés par le test. |
| NFR-S-003 | C1 001 | Deux projets aux droits distincts, preuve incomplète B03. |
| NFR-S-004 | C1 001 | Une trace CREATE liée au projet, événement, brouillon et clé dans la même transaction, jointure xmin lignes 137–145. |
| NFR-S-006 | C1–3 001 | PostgreSQL jetable et données synthétiques. Incident de génération initial écarté, preuves retenues sur schéma isolé A/B. |
| NFR-S-007 | C1 001 | Entrées via SecurityGateway et requireAccessible, GatewayBoundaryTest et DefaultGatewayTest réussis. |
| NFR-R-001 | C3 001 | Annulation après panne vérifiée par snapshot lignes 196–211. Conservation historique à confirmer B02. |
| NFR-R-002 | C1 001 | Même commande, même corps et en-têtes sans nouvel effet, lignes 146–152. |
| NFR-R-003 | C1 001 | Deux requêtes concurrentes, 201 et 409, gagnant relu dans competingPayloadsCannotOverwriteTheWinner. |
| NFR-R-004 et NFR-R-005 | C1 001 | Pannes simulées d’audit et d’autorisation, 503 puis reprise 201 et état antérieur inchangé avant reprise. |
| NFR-Q-001 | C1–3 001 | Compilation, typage et lint sans erreur observée. Pas de comparaison automatisée par paire disponible pour établir la variation des avertissements. |
| NFR-Q-006 et NFR-Q-007 | C1–3 001 | Revue ci-dessous et verifyModules réussi. |
| NFR-Q-009 | C2 001 | Échec web historique reproduit puis test strict vert et cas indexé ajouté, reçu a2/q2. |

### Conception et diagnostics

SOLID, ressource HTTP, validation et service transactionnel séparés. Contrats ProjectReferences et SecurityGateway étroits et réutilisés, pas de substitution incompatible constatée. Extension via Kind et politique explicite. DRY, règle de validation centralisée côté serveur, énumération et branchement à maintenir ensemble. KISS et YAGNI, document JSONB sans table par type ni publication anticipée. Lecture filtrée par projet et UUID, sans requête par propriété. Estimation mémoire proportionnelle au document et aux erreurs, sans mesure de charge ni budget imposé. Surveiller latence, conflits et 503 sans journaliser les corps. Normalisation dépendante de la forme générée, protégée par test strict. Anglais observé sur les changements de code, tests et migration.

### UI

Navigation et accessibilité non applicables. Aucun consommateur visuel de ModelDraft ou InputProblem trouvé hors génération dans web/src. Corps historique inchangé, aucune vue modifiée. Aucun navigateur, clavier, pointeur, dimension ou rapport axe revendiqué. NFR-A et E hors parcours, NFR-C hors changement CI/CD.

## Exécutions et limites

Depuis la racine sauf web, [reçu 001](../../cycles/001/task-001.md). Les codes d’exécution proviennent du cycle. Aucun service lancé par l’audit.

- JDK 25, intégrations 28/28 puis contrôle ciblé 44/44, code 0, build/039-integration.log et build/039-recheck.log, build/039-rapid-xml. Compilation, checkstyleMain, checkstyleTest, verifyModules et quarkusBuild rapportés réussis. Huit rapports Checkstyle sans erreur selon q1.
- Finale réservée révision 4, `.\gradlew.bat --offline --no-build-cache --rerun-tasks -x installWeb build` code 1, build/039-final.log:181–190 et XML. 183 tests comptés, 3 échecs, 0 ignoré. Une erreur d’initialisation masque trois tests hérités. 28 avertissements javac de classes Vert.x, avertissements JVM, inspection JetBrains non prouvée et facultative.
- Copies isolées tmp/clients-fq4bw_em/A et B, Node 22.20, npm ci hors ligne, generate:api, check, lint, test, build codes 0 selon reçu. Lecture directe test.log et build.log, 99/99 dans 13 fichiers par copie, builds 680 et 728 ms. Comparaison binaire locale, 75 fichiers identiques entre A, B et web/src/generated. OpenAPI 3.1 bêta selon générateur.
- Avis qa_trace t1 défavorable, 42 empreintes conformes et trois échecs confirmés. Copies web inaccessibles à t1, vérifiées par v1. Déclarations inspection et publication sans preuve écartées et retirées par le parent en révision 5. État local stop_required, aucun accord de reprise.
- Avis qa_governance g1 défavorable. [Registre](../../cycles/001/missions.json) valide, séparation a1/a2 et r1/r2, q1/q2. Lecture initiale involontaire du schéma localhost hors cible, suspension puis reprise sur schéma isolé, aucune exposition métier signalée. Frais et durées individuelles non vérifiables. Reprise consommée. Aucun cycle antérieur comparable.
- Git diff --check et contrôle du registre réussis. Revue humaine des preuves de compatibilité et de migration avant intégration. Aucune publication, documentation de livraison différée.

## Conversion et reprise

Passe locale qa_planification selon tasks-fr. B01 → 002, B02 → 003, B03 → 004, trois créations indépendantes P1, à traiter en série dans cet ordre. Première tâche corrective disponible 002. Aucun réemploi de 001, qui reste ouverte pour la réalisation globale. Les attentes historiques OpenAPI et Flyway ainsi que la preuve combinée de droits distincts sont des lacunes spécifiques découvertes en validation. Les contrôles ciblés se complètent avant une finale commune. Aucun constat résolu. Le plan du cycle 001 reste figé.

Reprise éventuelle sous mandat séparé, `$validation-workflow-fr story 039 avec corrections fiche docs/stories/039/validation/20261229-121449-7700bd5/B01.md`.

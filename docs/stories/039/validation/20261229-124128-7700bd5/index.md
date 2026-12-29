# Story 039, brouillons de domaine, cycle 002 — GO

Le 29 décembre 2026 à 12 h 41, les trois critères et les trois corrections du [premier audit](../20261229-121449-7700bd5/index.md) sont vérifiés. Aucune fiche ouverte, aucune tâche à créer ou à reprendre. Ce verdict porte sur le candidat local et ne vaut pas autorisation de publication.

## Cible et méthode

[Story](../../story.md), [conception](../../conception.md), [plan](../../cycles/002/plan.json), [qualité](../../cycles/002/qualite.md), [protocole](../../cycles/002/non-fonctionnel.md), [suivi](../../cycles/002/suivi.md), [MOD-01](../../../../specification/specification.md), [référence](../../../../reference/specification-cockpit-local.md) et [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md). La story couvre la définition générique de types. Relations, proposition par agents, publication et vues générées restent hors de cette étape de MOD-01.

- Worktree .worktrees/039, branche story/039, HEAD et base commune 7700bd50af7a67611b3de50504ccb72feba6478d. Aucun fichier indexé. Sur 70 chemins suivis signalés, 20 ont un diff effectif après normalisation des fins de ligne. 67 fichiers non suivis avant ce rapport, y compris les documents de story.
- Candidat f839b680fc2dc8c5007dcd936ebfbd3c20849db2708597558dc41ac40a9f4f6d, plan local révision 7. Les 39 entrées application, 5 qualité et 21 suivi de tmp/demande.json concordent après prise en compte des renommages en -done des quatre prompts et deux exemples HTTP. Les agrégats de build/verified2.log sont recoupés avec les rapports bruts.
- Vague 1, périmètre et métier. Gradle assemble modeling, la migration V1.6.0 ajoute model_drafts, foundation et gateway portent les nouveaux droits, infrastructure étend InputProblem. Tests Java, normalisation et tests web, client et documentation générés inclus. Aucun changement étranger repéré.
- Vagues 2 à 4, passes locales distinctes selon les profils de régression, architecture, robustesse, sécurité, performance, couverture, statique, exécution et exigences non fonctionnelles. Places limitées, sans indépendance entre ces passes. Audit en lecture des exécutions existantes, aucun service, aucune nouvelle finale. Vague 5 exclue. Vague 6, t2 et g2 indépendants puis synthèse locale v2. Seul cet index est ajouté par v2.

## Critères et couverture

Les numéros de ligne désignent ModelDraftResourceTest.java sous src/test/java/org/jaalon/iacockpit/modeling sauf mention contraire. Les XML finaux sont dans build/test-results/test.

| Critère et tâches | Risque et attendu | Résultat et preuve |
|---|---|---|
| C1, 001 et 004 | Projet autorisé, POST 201 et GET 200, UUID stables, refus sans effet | Lignes 94–154 et 178–245, identifiants distincts, JSONB égal au corps relu, ETag et Location conservés, 404 croisé et refus 403 sur le seul projet interdit. |
| C2, 001 et 002 | Quatre genres, obligation booléenne, choix distincts, doublons et incompatibilités localisés | Six cas ModelDraftValidationTest et lignes 157–175, 400 avec chemins name et options indexés, refus sans réservation de clé, contrat OpenAPI contrôlé en fin de classe. |
| C3, 001 et 003 | Créer deux types inconnus sans reconstruction, préserver les données actives | E2E API Quarkus, noms aléatoires Piece et Loan, projet et action inchangés après création, rejeu et conflit, lignes 76–154. Données historiques préservées à la migration. |

## Rapprochement du cycle 001

| Identifiant et priorité | Tâche et agent | État, preuve fraîche |
|---|---|---|
| B01 P1 | 002 fix_contrat | Résolu. InputValidationAssertions:122–151 exige cinq champs déclarés, quatre obligatoires et le tableau facultatif de FieldError. Corps historique exact conservé. 49 tests Action et 25 Projet réussis. |
| B02 P1 | 003 fix_backend | Résolu. UpgradedMutationTest:81–93 exige trois migrations de 1.3.0 à 1.6.0, document JSONB, table vide et données historiques intactes. Les 12 exécutions héritées passent, dont dix répétitions du conflit. |
| B03 P1 | 004 fix_droits | Résolu. Lignes 199–245, même acteur, A autorisé pendant le refus ciblé de B par double d’autorisation, lecture, création et rejeu refusés sans contenu métier ni en-têtes de succès. Instantané inchangé puis rejeu réussi après rétablissement. |

[Reçu 001](../../cycles/002/task-001.md), [B01](../20261229-121449-7700bd5/B01.md) et [002](../../cycles/002/task-002.md), [B02](../20261229-121449-7700bd5/B02.md) et [003](../../cycles/002/task-003.md), [B03](../20261229-121449-7700bd5/B03.md) et [004](../../cycles/002/task-004.md). Aucune dépendance ouverte ni récurrence observée. Le contrôle strict doit rendre un ordre vide. 005 serait le prochain numéro libre.

## Matrice non fonctionnelle

| Exigence | Critère et tâche | Attendu, observation et preuve |
|---|---|---|
| NFR-S-001 | C1 001, 004 | Autorisation serveur, refus sans mutation prouvé par les instantanés, lignes 178–245. |
| NFR-S-002 | C2 001 | Aucun marqueur synthétique privé dans le journal final et les XML après succès et refus. Réponse 400 et audit_log contrôlés lignes 157–175. |
| NFR-S-003 | C1 004 | Isolation à droits distincts, B03 vérifié avec droits simulés et stockage réel. |
| NFR-S-004 | C1 001 | CREATE corrélé au brouillon et au projet, jointure xmin du document, audit, événement et clé, lignes 137–145. |
| NFR-S-006 | C1–3 001–004 | Données synthétiques, PostgreSQL jetable selon reçus, schéma embarqué servi aux copies locales A/B. Aucune preuve du premier accès hors cible du cycle 001 utilisée pour valider le client. |
| NFR-S-007 | C1 001 | ModelDraftService demande SecurityGateway puis ProjectReferences. GatewayBoundaryTest vérifie les accès directs interdits, DefaultGatewayTest couvre les opérations refusées. |
| NFR-R-001 | C3 001, 003 | Panne avant validation transactionnelle, état initial conservé dans interruptedCreationRollsBackAndCanBeRetried. Migration vérifiée par B02. |
| NFR-R-002 | C1 001, 004 | Rejeu identique sans effet supplémentaire, instantanés et en-têtes identiques. |
| NFR-R-003 | C1 001 | Deux requêtes concurrentes sur une clé, 201 et 409, corps gagnant retrouvé au rejeu dans competingPayloadsCannotOverwriteTheWinner. Pas de comptage SQL séparé pour cette course. |
| NFR-R-004 et NFR-R-005 | C1 001 | Audit puis autorisation indisponibles, deux réponses 503, instantanés inchangés, reprise 201 après rétablissement. |
| NFR-Q-001 | C1–3 001–004 | Aucune erreur de compilation, typage ou lint. Détail ci-dessous. |
| NFR-Q-006 et NFR-Q-007 | C1–3 001 | Revue de conception ci-dessous, verifyModules et GatewayBoundaryTest réussis. |
| NFR-Q-009 | C1–3 002–004 | Les deux échecs de contrat et l’arrêt en initialisation du cycle 001 sont levés. Nouvelle preuve de droits distincts, sans fuite antérieure démontrée. Test strict du client historique conservé et cas indexé ajouté. |

### Revue de conception et exploitation

SOLID. La ressource HTTP délègue à un service transactionnel et la validation précède la conversion Jackson. Les petits contrats SecurityGateway et ProjectReferences suffisent au service, sans dépendance directe vers workspace ni changement de leurs préconditions. Le nouveau genre de ressource étend les décisions explicites de la passerelle. DRY. La règle des choix reste côté serveur, les valeurs de PropertyKind et le branchement de validation doivent évoluer ensemble. Le test du contrat contrôle les quatre valeurs. KISS et YAGNI. Un document JSONB par brouillon, une clé étrangère et une lecture filtrée par deux UUID évitent une table par type et toute publication anticipée. Anglais observé sur le code, la migration, les commentaires et tests modifiés.

Pas de requête par propriété. Mémoire estimée proportionnelle au document et aux erreurs, sans budget de charge imposé ni mesure de débit. Suivre latence, conflits et 503 sans enregistrer le contenu métier. Pas de nouvelle version externe identifiée, analyse de dépendances S5 non attestée. Examiner en revue humaine les alertes de packages et la normalisation spécifique à InputProblem lors des évolutions du générateur.

### UI et exclusions

Aucun usage de ModelDraft, FieldError ou InputProblem dans web/src hors client généré, réponses historiques préservées. Aucun écran ou état de navigation affecté. NFR-A et NFR-E hors périmètre, navigation et accessibilité non applicables. Aucun essai navigateur, pointeur, clavier, dimension CSS ou axe revendiqué. NFR-C hors modification CI/CD.

## Diagnostics et exécutions

Politique errors-v1 du plan. Toutes les lignes portent sur le candidat local ci-dessus. Les codes sont issus des reçus et journaux. Zéro erreur sur chaque outil requis exclut une erreur nouvelle ou aggravée. Aucun export apparié base/candidat ni classement automatique des avertissements disponible. La comparaison porte sur les erreurs constatées. Les avertissements sont informatifs.

| Outil et périmètre | Commande, preuve et code | Erreurs, avertissements et statut |
|---|---|---|
| JDK 25.0.5.1, Gradle 9.9.4 | compileJava, compileTestJava et verifyModules dans build/039-final2.log, 0 | 0 erreur, 28 avertissements javac sur classes Vert.x, également 28 au cycle précédent. Quatre messages de packages répartis, dont modeling dans les phases de test. Réussi. |
| Checkstyle 10.26.1, règles du dépôt | checkstyleMain et checkstyleTest, 0, huit XML sous build/reports/checkstyle de la racine et des modules | 96 entrées fichier, 0 erreur, 0 avertissement. Réussi. |
| TypeScript 5.9.3 et ESLint 10.17.0, copies web A/B | npm run check, npm run lint, 0 chacun, check.log et lint.log | 0 erreur et 0 avertissement dans chaque copie. Réussi. |
| OpenAPI Generator 7.28.0 | npm run generate:api, 0, generate-api.log A/B | 0 erreur, un avertissement de support bêta 3.1 par copie. 75 fichiers par copie, empreintes conformes au client local. |
| JetBrains Project_Default | Facultatif, aucune exécution attestée | Couverture, erreurs et avertissements faibles inconnus. |

Les notifications JVM sur l’accès natif de Gradle et le partage de classes concernent le lanceur et la JVM de test. Elles ne constituent pas des erreurs de compilation. Le message PowerShell sur le serveur de schéma correspond à une réponse HTTP 200.

- Racine, vérification rapide Gradle hors ligne sans cache, build/039-quick2.log et build/039-quick2-xml, code 0, 16/16 en 56 s. Intégration ciblée de cinq classes, build/039-integration2.log et build/039-integration2-xml, code 0, 115/115 en 47 s.
- Finale à la racine, `.\gradlew.bat --offline --no-build-cache --rerun-tasks -x installWeb build`, dépendances web déjà installées. Code 0, 104 s, 41 tâches exécutées dont buildWeb et quarkusBuild, 25 suites et 195 cas, aucun échec, aucune erreur ou omission. build/039-final2.log:262–263 et build/test-results/test.
- Node 22.20.0 dans tmp/clients-91_wuhd3/{A,B}/web. npm ci hors ligne, génération, typage, lint, npm test et npm run build, codes 0. Vitest 4.1.12, deux fois 99/99 dans 13 fichiers, Vite 7.3.8 en 567 et 571 ms. build/039-ab2.log, build/039-web2-counts.txt, test.log et build.log A/B. Publication du plan limitée à la reproduction locale des documents, aucune diffusion.
- Racine, git diff --check et python -B tools/workflow.py --story 039 --missions docs/stories/039/cycles/002/missions.json, codes 0. Story historique sans balisage NFR, matrice revue manuellement. Registre recontrôlé avant verdict.

## Avis et limites

qa_trace t2 favorable, 65 entrées et trois dépendances conformes, contrôles et clôtures recoupés. Conserver les rapports bruts avec les preuves du candidat, les attestations JSON seules ne suffisent pas. qa_governance g2 ne relève aucun dépassement ni exposition dans les pièces examinées. [Registre](../../cycles/002/missions.json) valide, auteurs et relecteurs r1 à r4 distincts, contrôle q1, trois fichiers de tests repris dans les mandats. Durées individuelles, coûts, isolation exhaustive et inventaire des appels externes non vérifiables. Deuxième cycle atteint, aucune troisième reprise automatique. Toute intégration reste une décision séparée.

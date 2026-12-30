# Story 040 — GO avec réserves

30 décembre 2026, heure de Paris. Audit complet du [brouillon de relations](../../story.md) sur `story/040`, cycle 002. Base, ancêtre commun et HEAD `a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec`. [Plan](../../cycles/002/plan.json), [matrice](../../cycles/002/qualite.md), [protocole](../../cycles/001/non-fonctionnel.md), [reçu et commandes](../../cycles/002/task-002.md), [suivi](../../cycles/002/suivi.md).

## Décision

Les deux réserves de test du cycle 001 sont levées. Les trois critères et les 23 exigences applicables sont vérifiés. La finale passe de 217 à 218 tests Java et de 99 à 101 tests web. Le scénario de correction et de relecture reste vert.

Seules subsistent deux vérifications explicitement facultatives, l’inspection IntelliJ et la démonstration d’identité binaire entre les constructions de recette et de finale. Elles motivent la mention « avec réserves » conformément à la grille de décision. Aucun défaut confirmé, risque produit à instruire ou contrôle obligatoire manquant. Aucune fiche ouverte, aucune tâche créée ni réemployée. Conversion des fiches et contrôle strict associés sans objet.

## Périmètre et comparaison

Le [choix du cycle 002](../../cycles/001/transmis.md) reprend deux réserves de l’[audit 001](../2026-12-30-0031-a9f96ce/index.md). La [tâche 001](../../story/task-001-done.md) couvre les relations dans le brouillon de [MOD-01](../../../../specification/specification.md), selon la [référence](../../../../reference/specification-cockpit-local.md) et la [conception](../../conception.md). Les propositions par agents, la publication et les vues d’objets actifs relèvent des étapes suivantes. La [tâche 002](../../story/task-002-done.md) ajoute uniquement des tests. La [note de limites](../../limites.md) distingue les contraintes d’utilisation des questions à observer.

- Index Git vide. 14 fichiers suivis avec diff effectif, dont le changelog de 001, trois sources Java de modeling, deux classes de test et huit fichiers générés. Les 67 autres fichiers signalés dans la génération n’ont pas de différence de contenu après normalisation des fins de ligne. Nouveaux fichiers à inclure lors d’une éventuelle livraison, notamment RelationExample.java, six sorties générées, deux tests web, le guide et les pièces de story. Aucune suppression ni modification étrangère identifiée.
- Candidat avant renommage du prompt `fa9ecb9596ec34701e0f846f3bd709c563686d52eb18e2c2b53239dfd182c213`, empreinte applicative `a5eac983ae6c71fee5ff44ad55564b1246a7a8f80759f07fc33dd8a07a2b1820`. Recalcul SHA-256 des fichiers de demande2.json après prise en compte du suffixe -done. 438 entrées applicatives, 190 de qualité et 9 de suivi identiques. Par rapport à demande.json de 001, seuls CHANGELOG.md, ModelDraftResourceTest.java et modelDraftConverters.test.ts diffèrent dans les entrées applicatives. Aucune évolution du code de production, de l’API ou du client entre les cycles.
- Rapports privés relatifs à `build/iac040/`. Sources sous `modeling/src/main/java/org/jaalon/iacockpit/modeling/` et tests Java sous `src/test/java/org/jaalon/iacockpit/modeling/`. Resource désigne ModelDraftResourceTest.java et Validation désigne ModelDraftValidationTest.java.

## Critères et couverture

| Critère et tâche | Risque et attendu | Résultat et preuve du cycle 002 |
|---|---|---|
| C1 · 001 | Deux entretiens possibles pour une candidature. Types locaux, bornes inclusives, cibles distinctes par source. | Résolution des noms vers les UUID du document. Zéro cible et plafond omis acceptés. Refus des doublons, valeurs mal typées et bornes invalides. ModelDraft.java 39–48, Validation 31–99, quick2/xml. |
| C2 · 001 | Refuser une référence hors périmètre sans divulgation ni écriture. Signaler des bornes contradictoires. | Deux projets, droit retiré sur le second. Même 400 indexé pour type absent et type inaccessible, sans écho ni effet. Droits revérifiés au rejeu. Erreur sur max inférieur au minimum. Resource 246–315, Validation 67–75, target2/xml et quick2/xml. |
| C3 · 001 | [Exemple](../../story/task-001-examples-done.http) à corriger, recharger et rejouer. | Deux cibles pour max 1 donnent 400 sur `relations[0].examples[0].targets` avec le motif. À 2 et même clé, 201 avec Location et ETag. GET 200, JSONB et rejeu identiques. À 3, conflit 409. À 1, refus 400 avant rejeu. Resource 108–148, web/tests/e2e/model-relations.test.ts 27–52, runtime2/results.json. |
| C1 et C3 · 002 | Éviter la perte de champs ou l’ajout de relations à une charge 039 dans le client. | Quatre convertisseurs appelés directement pour chaque format. Les objets lus et le JSON réellement sérialisé sont comparés séparément aux valeurs attendues. UUID, minimum zéro, maximum absent ou borné et exemples préservés. web/src/modelDraftConverters.test.ts 36–74, quick2/converters-ok.log. |
| C3 · 002 | Deux créations simultanées identiques avec relations et même clé doivent produire un seul ensemble d’effets. | Deux 201 avec corps, UUID, Location et ETag identiques. SQL confirme un brouillon dans le projet, JSONB conforme, une clé avec la réponse, une trace et un événement de création. Les contenus distincts conservent 201/409 et le rejeu du gagnant. Resource 347–414, comparaison avec before002.java et rapports target2/xml et final2/xml. |

### Interface

Aucun consommateur visuel de ModelDraft ni de la route model-drafts dans web/src. Le nouveau consommateur hors génération est un test. Aucun écran ou état de l’interface affecté. Navigation et accessibilité, navigateurs, dimensions 1280, 1440 et 412 px, clavier, pointeur, focus, axe et captures sont donc sans objet pour NFR-A et E1, E5, E6. Le test Playwright vérifie les échanges HTTP, sans rendu.

## Exécutions sur le candidat

Windows, Temurin 25.0.5.1, Gradle 9.9.4 depuis la racine avec `.\gradlew.bat --no-daemon --offline --max-workers=2 --no-build-cache -x installWeb` après installation des dépendances. Node 24.22.1 depuis web. Données fictives, ports dynamiques locaux et PostgreSQL 17 éphémère, une base à la fois. Une exécution fonctionnelle par phase sans préchauffage. Les lecteurs ont vérifié les preuves sans relance.

| Phase et commande | Code | Résultat et rapport |
|---|---|---|
| Vitest 4.1.12, npm.cmd test -- src/modelDraftConverters.test.ts | 0 | 2/2 en 1,05 s, quick2/converters-ok.log. Premier lancement bloqué avant test par EPERM esbuild dans le bac à sable, puis reprise autorisée. |
| compileJava compileTestJava checkstyleMain checkstyleTest verifyModules quarkusBuild test ciblé avec --rerun-tasks | 0 | 41 tâches, 22 Validation et 2 Boundary réussis, 73,9 s. quick2/gradle.log et quick2/xml. |
| Génération OpenAPI 7.28.0 sur copie isolée depuis le schéma embarqué | 0 | 81 fichiers identiques sur 81, web2/comparison.txt. Schéma `b8bb1b2c7d9f0bc15185550ff20e851301681b93e2a77d7e351f57c046e61e73`. |
| test ciblé ModelDraftResourceTest et DefaultGatewayTest | 0 | 12 et 22 réussis en 28,5 s, 5 tâches exécutées et 22 à jour. target2/gradle.log et target2/xml. |
| npm.cmd exec -- playwright test model-relations.test.ts, un worker, configuration isolée | 0 | 1 attendu et réussi en 1,44 s, aucun ignoré, instable ou inattendu. runtime2/results.json. |
| Finale réservée en révision 7, --rerun-tasks build | 0 | 41 tâches exécutées dont buildWeb, verifyModules et quarkusBuild. 218 tests dans 26 suites, zéro erreur, échec ou omission, 121,8 s. final2/gradle.log et final2/xml. |
| Finale web, npm.cmd test | 0 | 101 tests réussis dans 14 fichiers. Vitest indique 7,85 s, le reçu 8,8 s pour la commande. webfinal2/vitest.log. |

## Diagnostics et conception

`errors-v1` selon le plan, HEAD a9f96ce pour les deux états. Référence isolée `91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef`, instantané du travail local incluant le suivi lors de la comparaison `e6e3b9a8bba8702f6ecea7126dc6cb972092b95936f1d9cbb483fbba5728fa2b`. La comparaison via `tools/validation_summary.py --policy errors-v1` donne pass et continue, quatre paires complètes sans attente. Voir quick2/snapshot.json, quick2/summary.json et quick2/{outil}-{reference,candidate}.json. Les compteurs de source sont identiques sur les deux états.

| Outil, préfixe du profil | Portée et méthode | Code | Erreurs | Avertissements | Statut |
|---|---|---|---|---|---|
| javac 25.0.5.1, 16cee632 | Java, compileJava et compileTestJava | 0 | 0 | 0 | Conforme |
| Checkstyle 10.26.1, c3a1a52a | checkstyleMain et checkstyleTest, 8 XML et 98 fichiers | 0 | 0 | 0 | Conforme |
| TypeScript 5.9.3, 9c6b43bc | npm.cmd run check, sources et tests dont client, web2/check.log | 0 | 0 | 0 | Conforme |
| ESLint 10.17.0, 73501071 | npm.cmd run lint, hors client généré selon réglage existant, web2/lint.log | 0 | 0 | 0 | Conforme |
| IntelliJ | Inspection recommandée, aucune session lancée | — | inconnu | inconnu, faibles inclus | Non mesuré |

Les 28 avertissements Vert.x sont déjà présents en référence. Les messages JVM et la prise en charge bêta d’OpenAPI 3.1 concernent l’environnement ou les dépendances. Quarkus relève quatre fois des paquets partagés entre modules, comme en 001 (final2/gradle.log 93–117 et final1/gradle.log). Point de vigilance pour une évolution modulaire, sans échec de frontière. Aucun affaiblissement d’assertion constaté. Le code, les tests et les commentaires modifiés sont en anglais.

- SOLID. ModelDraftService 57–78 orchestre les droits et la transaction. ModelDraftValidation 34–82 contrôle les règles sans dépendre de la persistance. ModelDraft 39–48 résout les UUID localement. Le champ facultatif étend le contrat sans imposer de nouvelle interface. Aucune implémentation substituable modifiée. Les signatures Java des records évoluent, sans appelant externe identifié dans le dépôt. Le format HTTP 039 et l’empreinte sont couverts par Resource 166–173.
- DRY. Le serveur porte seul la règle. Les options et les cibles partagent checkLabels. Validation et résolution utilisent strip et CASE_INSENSITIVE_ORDER. La méthode concurrentPosts mutualise le départ tout en gardant les assertions de conflit et de rejeu séparées.
- KISS et YAGNI. Collections locales, branches courtes, aucun couplage supplémentaire entre modules. Les deux tests ciblés utilisent les interfaces existantes, sans nouvelle table ni abstraction de production.

## Traçabilité non fonctionnelle

[Référentiel](../../../../specification/exigences-non-fonctionnelles.md). Les six exigences reprises par 002 sont incluses dans les 23 de 001.

| Exigences | Tâches et critères | Attendu | Observation et preuve |
|---|---|---|---|
| NFR-E-007 | 001 C1, C3 | Automatiser le scénario essentiel | Correction et relecture vérifiées par Playwright, runtime2. |
| NFR-S-001, NFR-S-003, NFR-S-007 | 001 C2 | Contrôler les droits, isoler les projets, passer par la passerelle | Accès et rejeu recontrôlés, refus sans mutation, filtrage par projet. ModelDraftService 46–75, Resource 246–315, Boundary et DefaultGateway, final2/xml. |
| NFR-S-002, NFR-S-004 | 001 C2 | Protéger les journaux et tracer la création | Marqueur fictif absent des sorties vérifiées selon le reçu, détails sans exemple, trace et événement associés à la création. Resource 145–148, 204–211, 226–242 et 405–413. |
| NFR-S-006 | 001 et 002 C1–C3 | Isoler données et ressources | Projets fictifs et base jetable iac040. Inventaire final filtré vide au suivi de 00 h 55. |
| NFR-R-001, NFR-R-004 | 001 C2, C3 | État cohérent après échec et reprise explicite | Interruption simulée, 503 sans effet puis 201. Resource 329–346, final2/xml. |
| NFR-R-002, NFR-R-003 | 001 et 002 C3 | Effet unique et conflit détecté | Deux 201 avec effet unique pour la même charge, 201 et 409 pour des charges distinctes, gagnant relu. Ancienne empreinte préservée. Resource 108–148, 166–217, 347–414, target2/xml. |
| NFR-Q-001, NFR-Q-006 | 001 et 002 C1–C3 | Absence d’erreur nouvelle et revue de conception | Quatre comparaisons vertes, quick2, et revue détaillée ci-dessus. |
| NFR-Q-007, NFR-Q-009 | 001 C1–C3 | Respect des frontières et non-régression | verifyModules et Boundary réussis, quick2 et final2. Tests de refus et conservation du format 039. Aucune correction produit en 002. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | 001 C1–C3 | Périmètre justifié et exigences traçables | MOD-01, tâches, protocole et matrices rapprochés. Aucune exigence ajoutée sans accord. Explorations séparées. |
| NFR-W-005, NFR-W-008, NFR-W-009 | 001 C1–C3 | Réutilisation justifiée et contrôle des antériorités | Assertions relues, empreintes vérifiées, référence isolée inchangée. Aucun défaut antérieur démontré à reporter. |
| NFR-W-007 | 001 et 002 C1–C3 | Contrôles ciblés puis finale | [Preuves de 001](../../cycles/001/task-001.md), puis quick2, target2, runtime2 et finale unique réservée final2 et webfinal2. |

### Limites et exclusions

- Les deux POST sont lancés par deux travailleurs avec une barrière et des attentes bornées. Les effets finaux sont vérifiés en SQL. Le chevauchement des transactions et la perte d’une réponse après validation restent des explorations hors critères. Le nettoyage des tests suppose une base dédiée. Les droits retirés et la panne sont simulés sur une persistance réelle, sans contrôle de réseau dégradé.
- Pas de modification des mécanismes de restauration (R5), du verrouillage, de la CI ou de la promotion. Pas de seuil de charge ou de latence prescrit. Les tests de concurrence relèvent de l’intégrité des données, ce qui motive qa_robustesse. Aucune campagne qa_performance requise. L’analyse approfondie des dépendances inchangées reste exploratoire.
- L’inspection IDE et l’identité binaire ont été explicitement laissées facultatives. La recette HTTP a utilisé le paquet rapide et la finale a reconstruit le même candidat avec le même schéma. L’identité binaire, le retour vers un lecteur 039 et une base historique ne sont pas démontrés. Ce contrôle local ne qualifie aucun commit ou paquet à promouvoir.

## Avis indépendants et supervision

[Registre](../../cycles/002/missions.json) vérifié avant chaque lancement et avant verdict avec `python -B tools/workflow.py --missions docs/stories/040/cycles/002/missions.json`. Sessions locales préfixées `audit-002-`, profils TOML transmis à des agents génériques distincts en contexte vierge, deux lecteurs simultanés au plus. Aucune écriture des lecteurs, aucune sous-délégation supplémentaire. Lectures PowerShell des sources, rapports, documents et Git. Modèles individuels et coûts non exposés. Heures arrondies, moins de deux minutes par lecteur.

| Heure de début | Mission | Résultat |
|---|---|---|
| 00 h 55 | qa_perimetre, qa_metier | Périmètre cohérent et C1–C3 favorables. |
| 00 h 56–57 | qa_regression, qa_architecture | Compatibilité HTTP 039 et architecture favorables. La normalisation des noms reste à faire évoluer de concert. |
| 00 h 57–58 | qa_robustesse, qa_securite | Reprise, conflit, unicité et non-divulgation favorables. Aucun sondage ni interruption, résultat transmis et consigné à 00 h 58. |
| 00 h 58 | qa_couverture | Aucun manque obligatoire. Les deux limites exploratoires de concurrence et de réseau figurent ci-dessus. |
| 00 h 59 | qa_statique | Quatre comparaisons conformes. |
| 01 h 00–01 | qa_execution, qa_nonfunctional | Fraîcheur et totaux confirmés, seuils du protocole atteints. |
| 01 h 02 | qa_trace, qa_governance | Les 23 NFR sont reliées au candidat, dont les six de 002. Aucun dépassement de mandat ou de budget relevé. |
| 01 h 03 | qa_synthese | GO avec réserves facultatives. Deux compléments de test vérifiés, aucun blocage. |

Le parent a assuré l’exécution sur environnement isolé et la réservation de la finale. Le rôle qa_execution de l’audit a examiné les rapports indépendamment. Les pièces ne prouvent pas à elles seules l’isolation technique ni l’absence absolue d’appel externe. Les coûts sont inconnus.

De 00 h 55 à 01 h 04, le coordinateur story_validation a vérifié les mandats, le diff, les empreintes, les rapports et les liens. Vague 5 exclue en audit. Diff produit et index Git inchangés après les revues. Seule écriture du coordinateur, cet index. La supervision humaine reste responsable de toute livraison. Inclure les nouveaux fichiers et vérifier le diff indexé avant toute proposition d’intégration. La mise à jour éventuelle du guide et du changelog relève de la phase documentaire après décision confirmée.

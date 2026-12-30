# Tâche 002 · Deux réserves de test du cycle 001

[Plan](plan.json), [matrice](qualite.md), [registre](missions.json), [chronologie](suivi.md). Base story/040 a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Candidat fa9ecb9596ec34701e0f846f3bd709c563686d52eb18e2c2b53239dfd182c213 avant renommage du prompt. Empreinte applicative a5eac983ae6c71fee5ff44ad55564b1246a7a8f80759f07fc33dd8a07a2b1820. Rapports privés sous build/iac040.

## Mandat et relecture

- story_realisation, 00 h 46–00 h 47. Seules écritures dans src/test/java/org/jaalon/iacockpit/modeling/ModelDraftResourceTest.java et web/src/modelDraftConverters.test.ts. Aucun changement de fonctionnalité ni de client généré. État précédent du test Java conservé sous before002.java.
- story_relecture, 00 h 48–00 h 49. Avis favorable en lecture seule. Départ concurrent mutualisé, assertions métier séparées, aucun affaiblissement du conflit existant, données synthétiques locales et aucune abstraction de production. Code et tests en anglais. La barrière aligne les départs sans mesurer le chevauchement des transactions SQL.
- qa_increment, 00 h 48–00 h 51, contrôles rapides favorables. Coordinateur pour Vitest ciblé et qa_execution à partir de 00 h 51. Contextes distincts pour auteur, relecteur et contrôle rapide. Modèles et coûts non exposés, heures arrondies. Aucune reprise de code.

## Résultats

Commandes Gradle depuis la racine sous Temurin 25.0.5.1 avec .\gradlew.bat --no-daemon --offline --max-workers=2 --no-build-cache -x installWeb (dépendances déjà installées). Web sous Node 24.22.1 depuis web. Codes 0 sauf incident de lancement indiqué.

- C1 et C3, npm.cmd test -- src/modelDraftConverters.test.ts. Premier démarrage esbuild refusé par le bac à sable, EPERM avant test. Relance autorisée, 2/2 en 1,05 s, quick2/converters-ok.log. Les quatre convertisseurs appelés directement conservent le format 039 sans relations et le 040 avec UUID, minimum zéro, maximum absent ou borné et exemples.
- Q1, Q6. compileJava compileTestJava checkstyleMain checkstyleTest verifyModules quarkusBuild test --tests '*ModelDraftValidationTest' --tests '*ModelDraftBoundaryTest' --rerun-tasks. 41 tâches, 24/24 en 73,9 s, quick2/gradle.log et quick2/xml. Huit rapports Checkstyle, 98 fichiers sans diagnostic. npm.cmd run check et npm.cmd run lint réussis. Génération depuis le schéma embarqué sur copie isolée après npm ci hors ligne, 81 fichiers identiques, web2/comparison.txt. Comparaison errors-v1 des quatre outils avec la référence isolée inchangée de 001, snapshot e6e3b9a8 incluant le suivi, quick2/summary.json, aucune régression. Avertissements JVM, Vert.x, paquets partagés Quarkus et prise en charge bêta OpenAPI 3.1. Revue SOLID, DRY, KISS, YAGNI ci-dessus.
- R2, R3 et S6. test --tests '*ModelDraftResourceTest' --tests '*DefaultGatewayTest', 34/34 en 28,5 s, target2/xml. Deux POST simultanés identiques, deux 201, mêmes corps, Location, ETag et UUID. Un brouillon pour le projet, document JSONB égal à la réponse, une clé avec la réponse attendue, une trace et un événement de création. Le cas concurrent de contenus distincts renvoie 201 et 409. Données fictives sur PostgreSQL 17 éphémère iac040-pg, tmpfs et ports dynamiques.
- C2 et C3. Contrôles de droits et de refus de target2, absence de marqueur dans les journaux contrôlés. npm.cmd exec -- playwright test model-relations.test.ts --workers=1 --config <configuration temporaire iac040>, correction puis relecture sur une nouvelle base et le paquet rapide, 1/1 en 1,44 s, runtime2/results.json. Aucun écran modifié.
- W7. Réservation start révision 7. Gradle --rerun-tasks build sans cache, code 0 en 121,8 s, 41 tâches, 218 tests dans 26 suites, zéro erreur, échec ou omission. npm.cmd test, code 0 en 8,8 s, 101 tests dans 14 fichiers. Voir final2/xml, final2/gradle.log et webfinal2/vitest.log. Les suites incluent les deux compléments et les tests antérieurs. Même schéma embarqué SHA-256 b8bb1b2c7d9f0bc15185550ff20e851301681b93e2a77d7e351f57c046e61e73. Identité binaire et inspection IDE facultatives non vérifiées.

[Prompt clôturé](../../story/task-002-done.md). [Limites et retours](../../limites.md). Aucun changement de comportement utilisateur.

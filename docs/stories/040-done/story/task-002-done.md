# Tâche #002 — Story #040 — Vérifier l’unicité et les conversions

- Dépend de : #001
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-R-002 NFR-R-003 NFR-Q-001 NFR-Q-006 NFR-S-006 NFR-W-007

Lire AGENTS.md, CONTRIBUTING.md, [story](../story.md), [conception](../conception.md), [protocole](../non-fonctionnel.md), [matrice](../qualite.md) et [réserves](../validation/2026-12-30-0031-a9f96ce/index.md). JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun Git en écriture. Conserver toutes les assertions précédentes.

## Objectif C1 et C3

Dans src/test/java/org/jaalon/iacockpit/modeling/ModelDraftResourceTest.java, synchroniser deux POST identiques du même brouillon avec relations et même clé, départ commun et attentes bornées. Deux réponses 201 identiques, même Location, ETag et identifiants. Prouver en SQL une seule création dans le projet et l’unicité des effets persistants associés, clé, trace et événement. Conserver le test de concurrence de contenus différents.

Dans web/src/modelDraftConverters.test.ts, appeler directement les convertisseurs générés de requête et réponse dans les deux sens, formes 039 sans relations et 040 avec relations. Vérifier le JSON réellement sérialisé et les champs attendus indépendamment du retour, notamment zéro, plafond absent, exemples et UUID. Aucun changement de production ou de génération.

## Fin — tests verts

Depuis web, npm.cmd test -- src/modelDraftConverters.test.ts, npm.cmd run check et npm.cmd run lint. Depuis la racine, .\gradlew.bat --offline --no-build-cache --max-workers=2 -x installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules quarkusBuild test --tests '*ModelDraftValidationTest' --tests '*ModelDraftBoundaryTest'. Après revue et contrôles rapides, mêmes options Gradle avec test --tests '*ModelDraftResourceTest' --tests '*DefaultGatewayTest' sur PostgreSQL 17 jetable iac040 et ports dynamiques. Zéro échec ou omission, comparaison errors-v1. Le coordinateur exécute les commandes, la recette Playwright API et la finale réservée. Documenter les preuves et limites, sans nouvelle fonctionnalité. Clôture par le coordinateur après validation.

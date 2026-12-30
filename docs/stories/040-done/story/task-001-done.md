# Tâche #001 - Story #040 - Définir les relations et vérifier les exemples par API

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009
- Lire [story](../story.md), [conception](../conception.md), [matrice](../qualite.md), [protocole](../non-fonctionnel.md), AGENTS.md et CONTRIBUTING.md.

## Prompt
JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun Git en écriture, publication ou modification IDE. Préserver les travaux existants. Un seul auteur.

Étendre ModelDraftRequest, ModelDraftValidation et ModelDraft dans modeling selon la conception, avec listes facultatives et erreurs de champ avant liaison Jackson. Réutiliser la transaction, la politique et le document 039. Conserver la forme historique quand relations manque. Régénérer web/src/generated depuis le schéma du paquet. Ne pas modifier le client à la main.

## Critère de fin — tests verts
- C1. Dans src/test/java/org/jaalon/iacockpit/modeling, couvrir les bornes, le typage strict, la résolution locale, les doublons et plusieurs cibles. C2. Comparer refus pour cible absente et extérieure, deux projets synthétiques, aucune fuite ni effet, droits et rejeu. C3. Vérifier exemples indexés, refus puis correction, JSONB, identifiants stables, ancienne empreinte, conflit 409. Ajouter le parcours HTTP Playwright dans web/tests/e2e/model-relations.test.ts.
- Depuis la racine, utiliser .\gradlew.bat --offline --max-workers=2 --no-build-cache -x installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules quarkusBuild test --tests '*ModelDraftValidationTest' --tests '*ModelDraftBoundaryTest' (ajouter les nouvelles classes unitaires). Depuis web, npm.cmd run generate:api avec OPENAPI_URL du schéma embarqué servi en boucle locale dynamique, puis npm.cmd run check et npm.cmd run lint. Vérifier la reproductibilité sur copie isolée.
- Après accord de relecture et tests rapides, le coordinateur lance .\gradlew.bat --offline --max-workers=2 --no-build-cache -x installWeb test --tests '*ModelDraftResourceTest' --tests '*DefaultGatewayTest' avec PostgreSQL 17 jetable iac040 et QUARKUS_HTTP_TEST_PORT=0. Depuis web, npm.cmd exec -- playwright test model-relations.test.ts --workers=1 --config <configuration temporaire iac040 avec baseURL du paquet isolé>. Aucun port fixe, aucune pile existante.
- Zéro échec, aucune assertion affaiblie, seuils et contrôles de la matrice. Clôture par le parent après preuves et revue uniquement, avec suffixe -done sur prompt et exemple HTTP.

## Documentation
Exemple task-001-examples.http. Transmettre pour story-docs le parcours de correction, les limites et les garanties constatées. Pas de publication du brouillon.

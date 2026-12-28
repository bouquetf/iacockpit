# Reçu initial de la tâche 001, story 035

Sur 0178e43, auteur dev035 (story_realisation), revue review035 (story_relecture). Inventaire privé build/inputs-2.json. Le premier état n’autorise pas la clôture. Les résultats sont ceux déclarés par l’auteur sauf vérification citée.

Avant, les projets ne portaient aucune configuration de rôle. Désormais une migration additive et un catalogue Git local permettent une association facultative. Le manifeste YAML et les deux rôles sont épinglés ensemble au même SHA. Le catalogue accepte 16 révisions autorisées au maximum. Dockerfile a été ajouté explicitement au mandat pour Git CLI.

- .\gradlew.bat --offline --max-workers=2 checkstyleMain test --tests "*Profile*" -x installWeb checkstyleTest — code 0, 13 JUnit, aucun ignoré, build/test-results/test/TEST-org.jaalon.iacockpit.project.ProfileTest.xml.
- npm.cmd --prefix web test -- Profile — 2 réussites, code 0.
- npm.cmd --prefix web test -- project-editor components project-contract generated-client-contract generation --maxWorkers=2 — 57 réussites, code 0.
- npm.cmd --prefix web run check puis npm.cmd --prefix web run lint — codes 0. Génération OpenAPI locale. Avertissements Gradle de packages répartis entre modules.

python -B tools/workflow.py --story 035 et git diff --check ont rendu 0. Correspondance NFR manuelle pour cette story ancienne. Pour les deux applications web, le cache npm et le générateur 7.28.0 vérifié sont préinstallés, installWeb exclu pour préserver ces entrées.

## Relecture

review035 confirme la conformité des empreintes et de Checkstyle. Renforcer le témoin serveur sur refus et vérifier la fidélité des revues après redémarrage. Vérifier droits, concurrence et historique Flyway sur PostgreSQL jetable.

Les contrôles du [protocole](non-fonctionnel.md) non attestés restent à prouver. Une nouvelle empreinte implique de rejouer les contrôles touchés.

## Périmètre initial

- `Dockerfile`
- `compose.yaml`
- `src/main/resources/db/migration/V1.5.0__project_profile.sql`
- `src/test/java/org/jaalon/iacockpit/project/ProfileTest.java`
- `src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java`
- `src/test/resources/profile.yaml`
- `tools/verify_project_profiles.py`
- `web/src/components/ProfileChoice.tsx`
- `web/src/components/ProjectEditor.tsx`
- `web/src/components/ProjectList.tsx`
- `web/src/generated/.openapi-generator/FILES`
- `web/src/generated/README.md`
- `web/src/generated/apis/ProjectResourceApi.ts`
- `web/src/generated/docs/ProfileAgent.md`
- `web/src/generated/docs/ProfileChoices.md`
- `web/src/generated/docs/ProfileDefinition.md`
- `web/src/generated/docs/ProjectCreateRequest.md`
- `web/src/generated/docs/ProjectDTO.md`
- `web/src/generated/docs/ProjectPatchRequest.md`
- `web/src/generated/docs/ProjectProfile.md`
- `web/src/generated/docs/ProjectResourceApi.md`
- `web/src/generated/models/ProfileAgent.ts`
- `web/src/generated/models/ProfileChoices.ts`
- `web/src/generated/models/ProfileDefinition.ts`
- `web/src/generated/models/ProjectCreateRequest.ts`
- `web/src/generated/models/ProjectDTO.ts`
- `web/src/generated/models/ProjectPatchRequest.ts`
- `web/src/generated/models/ProjectProfile.ts`
- `web/src/generated/models/base.ts`
- `web/src/generated/models/index.ts`
- `web/tests/Profile.test.tsx`
- `web/tests/e2e/profile-restart.mjs`
- `web/tests/e2e/project-errors.test.ts`
- `web/tests/e2e/ui.test.ts`
- `workspace/build.gradle.kts`
- `workspace/src/main/java/org/jaalon/iacockpit/project/GitProfiles.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProfileCatalog.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProfileManifest.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/Project.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectCreateRequest.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectDTO.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectPatchRequest.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectProfile.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectResource.java`
- `workspace/src/main/java/org/jaalon/iacockpit/project/ProjectService.java`
- `workspace/src/main/resources/profile.schema.json`

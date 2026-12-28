# Reçu initial de la tâche 001, story 062

Sur 0178e43, auteur dev062 (story_realisation), revue review062 (story_relecture). Inventaire privé build/inputs-2.json. Le premier état n’autorise pas la clôture. Les résultats sont ceux déclarés par l’auteur sauf vérification citée.

Avant, ProjectDetail ne présentait pas les stories. Le collecteur de plans et la projection autorisée alimentent la vue toutes les 5 secondes. compose.ui.yaml a été ajouté explicitement au mandat pour les essais.

- .\gradlew.bat --offline --max-workers=2 checkstyleMain test --tests "*Tracking*" -x installWeb — code 0, 3 JUnit, aucun ignoré, build/test-results/test/TEST-org.jaalon.iacockpit.TrackingReaderTest.xml.
- npm.cmd --prefix web run check, npm.cmd --prefix web run lint et npm.cmd --prefix web test -- Tracking — codes 0, 3 Vitest.
- python -B tools/test_tracking.py — 3 tests, code 0. python -B tools/tracking.py --repository . --project 00000000-0000-0000-0000-000000000062 --output build/tracking — code 0, 66 stories et 12 audits.

python -B tools/workflow.py --story 062 et git diff --check ont rendu 0. Correspondance NFR manuelle pour cette story ancienne. Pour les deux applications web, le cache npm et le générateur 7.28.0 vérifié sont préinstallés, installWeb exclu pour préserver ces entrées.

## Relecture

review062 a reproduit la réapparition d’un essai dépassé avec une séquence élevée et la confusion entre base et intégration de #032. Demande de reprise ciblée à fix062. La fraîcheur réelle du parcours et la révocation restent à vérifier.

Les contrôles du [protocole](non-fonctionnel.md) non attestés restent à prouver. Une nouvelle empreinte implique de rejouer les contrôles touchés.

## Périmètre initial

- `compose.ui.yaml`
- `src/main/java/org/jaalon/iacockpit/ProjectTrackingResource.java`
- `src/main/java/org/jaalon/iacockpit/TrackingReader.java`
- `src/main/java/org/jaalon/iacockpit/TrackingSnapshot.java`
- `src/test/java/org/jaalon/iacockpit/TrackingReaderTest.java`
- `tools/test_tracking.py`
- `tools/tracking.py`
- `web/src/components/ProjectDetail.tsx`
- `web/src/components/ProjectTracking.tsx`
- `web/src/components/tracking.css`
- `web/src/components/useTracking.ts`
- `web/src/generated/.openapi-generator/FILES`
- `web/src/generated/README.md`
- `web/src/generated/apis/ProjectResourceApi.ts`
- `web/src/generated/docs/ProjectResourceApi.md`
- `web/src/generated/docs/TrackingEvidence.md`
- `web/src/generated/docs/TrackingPlan.md`
- `web/src/generated/docs/TrackingSnapshot.md`
- `web/src/generated/docs/TrackingStory.md`
- `web/src/generated/models/TrackingEvidence.ts`
- `web/src/generated/models/TrackingPlan.ts`
- `web/src/generated/models/TrackingSnapshot.ts`
- `web/src/generated/models/TrackingStory.ts`
- `web/src/generated/models/base.ts`
- `web/src/generated/models/index.ts`
- `web/tests/OutageAuthorizationService.java`
- `web/tests/Tracking.test.tsx`
- `web/tests/e2e/Tracking.test.ts`

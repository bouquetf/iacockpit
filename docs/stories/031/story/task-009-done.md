# Tâche #009 - Story #031 : Conserver les quatre espions Quarkus

## Objectif
Lever les diagnostics de la fiche en préservant les garanties métier et la couverture.

## Contexte
- Story #031 : [C1 à C3](../story.md), [conception](../conception.md), [qualité](../qualite.md)
- Dépend de : Aucune
- Nécessaire pour : Tâche #004
- Constats : B07
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Fiche : [B07](../validation/2026-12-24-1431-ea3d284/B07.md)

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Appliquer regressions-v1 du cycle 004 sur ea3d284 et tout l’état local. Avant correction, vérifier le modèle Gradle importé, les plugins et les métadonnées puis reproduire les occurrences de la fiche dans build/validation/031-004-4/java.txt. Limiter le changement au mécanisme confirmé et à ses tests. Si infirmé, restituer les preuves sans changement.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/test/java/org/jaalon/iacockpit/gateway/GatewayTest.java et MutationAssertions.java du même dossier | Examiner et adapter | Conserver les quatre espions Quarkus |

### Signatures / Structures
Qualifier les quatre WARNING unused des @InjectSpy sur ActionRepository actions, ProjectRepository projects, AuditService audit et IdempotencyService results. Conserver les espions actifs sur les instances réelles, les appels vérifiés et les injections de panne après flush.

### Tests à implémenter
Dans GatewayTest, vérifier le refus avant appel aux dépôts en panne et pour alias inconnu. Dans FreshMutationTest et UpgradedMutationTest, préserver dix courses par état avec un 200 et un 412, ETag 8. Vérifier zéro effet après panne puis une reprise avec un seul résultat réussi, audit et événement, même après rejeu.

### Critère de fin - tests verts (obligatoire)
1. À la racine .worktrees/031 sous PowerShell, vérifier `git rev-parse --show-toplevel`, `git rev-parse HEAD`, `git diff --name-status ea3d284`, `git status --short --untracked-files=all` et `.\gradlew.bat --version`. JDK 25 pour SDK, Gradle et inspections.
2. Sur Docker dédié sans connexion externe, définir `$env:QUARKUS_HTTP_TEST_PORT='0'` et `$env:QUARKUS_DATASOURCE_DEVSERVICES_IMAGE_NAME='postgres:17'`. Exécuter `.\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules`, `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `.\gradlew.bat test --tests '*GatewayTest' --tests '*FreshMutationTest' --tests '*UpgradedMutationTest'` puis `.\gradlew.bat build`. Exiger les codes 0 et vérifier les XML ciblés avant le build puis ceux de la suite complète.
3. Suivre le [protocole](../../../guides/workflow.md#comparer-les-diagnostics-statiques) avec `python -B tools/diagnostics.py --target ea3d284 --snapshot`. Sur deux copies isolées indexées, utiliser IDEA IU-263.9005.84, Inspect Code, Project Default Git et portée file:*.java sur les sources Gradle, puis couvrir les autres chemins affectés. Vérifier versions, empreintes stables avant et après, XML et couverture nominative. Pour chaque outil, placer deux exports normalisés frais dans build/validation puis lancer `python -B tools/diagnostics.py --target ea3d284 build/validation/reference.json build/validation/candidate.json`.
4. Exiger la disparition des occurrences de la fiche et aucune régression imputable au changement. Ventiler les autres causes ouvertes sans déclarer la comparaison globale verte avant #004. Zéro new ou worsened même faible sur le périmètre confié. Suspendre si pending ou preuve incomplète. Aucune exclusion, neutralisation, réduction d’assertion ou suppression de test. Après succès et revue indépendante, seul le coordinateur renomme en `task-009-done.md`.

### Documentation
Transmettre à #004 et au coordinateur les versions, durées, codes, empreintes, classes de diagnostics et rapports expurgés. Signaler à story-docs après GO les garanties observées et limites des preuves sur les droits et le rejeu. Aucun changement de contrat HTTP ni publication ici.

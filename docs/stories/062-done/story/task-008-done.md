# Tâche #008 - Story #062 : Préserver le verdict du cycle sans qualifier une révision inconnue

## Objectif
Retrouver le verdict du cycle ouvert lorsque la CI signale un SHA non confirmé pour la même tentative, sans transférer ses preuves ni proposer l’intégration de ce SHA sur cette base.

## Contexte
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- NFR: NFR-C-006 NFR-Q-009 NFR-R-002
- [Story #062](../story.md) C1 C3 C4 et [fiche B06](../validation/2026-12-28-0202-0178e43/B06.md)
- Constats : B06
- Dépend de : Aucune

## Prompt
Sur mandat explicite, lire AGENTS.md et CONTRIBUTING.md. JDK 25, code, tests, commentaires et messages de commit en anglais. Aucun commit ni publication. Reproduire B06 sur données synthétiques avant changement. Distinguer identité de cycle et preuve d’identité du candidat. Le SHA du plan désigne la base. Préserver les contrôles de 002 et 003, les droits et la compatibilité des instantanés. Si le contrat ou la vue doit évoluer, coordonner les modifications associées avec le parent et les spécialistes avant écriture. Régénérer les sources depuis leurs entrées.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/tracking.py:281–296 et tools/test_tracking.py | Modifier | Séparer les portées et couvrir les transitions |
| src/main/java/org/jaalon/iacockpit/TrackingReader.java et TrackingSnapshot.java | Vérifier | Valider uniquement les données autorisées |
| web/src/components/ProjectTracking.tsx:7–23,64–90 et web/tests/Tracking.test.tsx | Vérifier | Libellés, agrégats, décision et accès au verdict |

### Signatures / Structures
collect_story(folder, milestones, journal, history, project), résultat avec attempt=1 et verdict sans revision. Observer GET /api/v1/projects/{projectId}/tracking via [exemple isolé](task-008-examples-done.http). Ne pas réutiliser aveuglément verdict pour validated ou decision.

### Tests à implémenter
Rejouer le même cycle avant puis après CI PASSED de tentative 1 et répéter le signal. Exiger conservation du verdict de cycle explicitement non rattaché, aucun doublon ni preuve transférée. Vérifier la révision confirmée, les SHA contradictoires puis la tentative 2 sans héritage du GO ni de l’ancienne URL. Vérifier les états visibles et la décision sur ces données.

### Critère de fin - tests verts
Depuis la racine, python -B tools/test_tracking.py -v puis .\gradlew.bat --offline checkstyleMain test --tests "*Tracking*" puis npm.cmd --prefix web run check, npm.cmd --prefix web run lint, npm.cmd --prefix web test -- Tracking et python -B tools/workflow.py --story 062. Après revue et réservation, partager la qualification du candidat dont powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 sur pile jetable. Sorties 0 sans omission, seuil de 6 s pour le suivi sain. Clôture et renommage avec exemple par le coordinateur après validation uniquement.

### Documentation
Joindre au reçu preuves avant/après, limites et empreintes. Transmettre à story-docs la distinction entre verdict du cycle et validation du SHA pour docs/functional/062.md et CHANGELOG.md.

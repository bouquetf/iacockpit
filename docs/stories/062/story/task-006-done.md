# Tâche #006 - Story #062 : Isoler la révocation dans le parcours Playwright

## Objectif
Ouvrir les deux projets successifs à 320 et 1280 px sur la même pile et vérifier le refus de suivi à chaque largeur sans laisser de refus actif pour le scénario suivant.

## Contexte
- Priorité : P0
- Responsable : fix_interface
- Relecteur : qa_navigation
- NFR: NFR-E-007 NFR-Q-009
- [Story #062](../story.md) C6 et [fiche B04](../validation/2026-12-27-2313-0178e43/B04.md)
- Constats : B04
- Dépend de : Aucune
- Traiter avant la qualification finale 005. La tâche 001 conserve le parcours global.

## Prompt
Sur mandat explicite, lire AGENTS.md et CONTRIBUTING.md. Respecter JDK 25 et écrire le test et les commentaires en anglais. Reproduire sur la pile jetable de la story. Le GET de la liste à 1280 répond 403 après la révocation à 320, contre 200 attendu. Vérifier l’hypothèse du fichier de refus persistant. Si infirmée, restituer les traces et demander revue avant tout autre changement. Aucun commit ni publication.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/Tracking.test.ts:7-100 | Modifier | Borner la durée de la faute simulée et vérifier la disponibilité de la liste |
| web/tests/OutageAuthorizationService.java:21-23 et workspace/src/main/java/org/jaalon/iacockpit/project/ProjectService.java:38-43 | Lire | Vérifier le refus par élément sans modifier les droits |

### Signatures / Structures
`test('tracks two stories without mutations at ' + width, async ({ page }, info) => …)` utilise `projectId` et `writeFile('/faults/deny-' + projectId, '', { flag: 'wx' })`. Préserver la création exclusive et libérer uniquement le marqueur créé avec succès par ce test dans une clause finally.

### Tests à implémenter
Garder les assertions de révocation 403, purge, focus, axe et absence de mutation. Après libération, vérifier que la liste répond 200 et contient le projet autorisé. Vérifier le passage consécutif des deux tailles sans relance de pile. Prévoir le cas d’une assertion interrompue sans détruire une faute étrangère. Ne pas modifier le produit, les délais ou les références visuelles.

### Critère de fin - tests verts
Depuis la racine, `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`. Faire relire puis, sur réservation et mandat, faire exécuter par qa_execution `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Sorties 0, aucune omission. Partager la preuve avec 005 sur candidat identique. Seul le coordinateur renomme en task-006-done.md après validation.

### Documentation
Joindre au reçu du cycle les résultats, codes HTTP, révision et traces expurgées avant et après. Aucun changement de contrat API ou guide utilisateur.
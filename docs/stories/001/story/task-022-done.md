# Tâche #022 - Story #001 : Éviter le cumul des rôles principal et secondaire

## Objectif
Éviter le cumul des rôles principal et secondaire.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M14
- Fiche : [M14](../validation/2026-12-20-1316-494158b/M14.md) · P1 · à corriger
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Tâche #017
- Alignement sur les travaux terminés — 003 et 007.

Le POST interdit de lier le projet principal mais le PATCH inverse affecte primaryProjectId sans contrôler le lien existant. La liste dédupliquée masque la relation contradictoire, contraire à la tâche 003.

## Prompt
Reproduire le défaut sur données isolées avant correction.

Privilégier le refus selon la règle déjà utilisée dans addProjectLink. Garantir la cohérence dans la transaction et préserver les vérifications de droits, de version et de rejeu.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/ pour les classes Java, action/ActionService.java:140–142,193–199 | Examiner | Limiter la correction aux sources nécessaires |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
patchAction(UUID, ActionPatchRequest, Long, String, String), addProjectLink(UUID, UUID, Long, String, String), ActionProjectLink.Id(actionId, projectId).

### Tests à implémenter
Créer une action principale A, ajouter un lien B puis promouvoir B par PATCH avec la révision reçue. Lire également la table des liens.

Après refus, vérifier A principal, B lié, révision et audit inchangés. Tester aussi le sens inverse, le transfert vers C sans lien et les deux valeurs de includeLinked.

- [ ] Refuser explicitement la promotion conflictuelle ou retirer le lien atomiquement avec audit cohérent. Conserver l’UUID et une seule occurrence. Tester la promotion vers un projet sans lien.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_robustesse, renommer en `task-022-done.md` et l’exemple en `task-022-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter la règle de promotion et son résultat HTTP dans `docs/guides/gestion-projets-actions.md` si nécessaire. Aligner les annotations OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-022-examples.http`

# Tâche #034 - Story #001 : Départager deux premières planifications concurrentes

## Objectif
Déterminer si la première insertion peut masquer un conflit de révision. Critère 5.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M25
- Fiche : [M25](../validation/2026-12-20-1605-494158b/M25.md) · P2 · à confirmer
- Responsable : `fix_backend` · Relecture : `qa_robustesse`
- Dépend de : Aucune

## Prompt
Commencer par un test de caractérisation PostgreSQL inspiré de la tâche #020. Synchroniser deux transactions après lecture de la même action sans échéance et avant écriture avec une barrière bornée. Relever ordre SQL et réponses. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon corriger uniquement le conflit établi, sans convertir toutes les erreurs de contrainte en 412.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/java/org/jaalon/iacockpit/action/ActionService.java, ActionPlanning.java et ActionResource.java | Examiner | Limiter la correction à la cause confirmée. |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java et src/test/java/org/jaalon/iacockpit/ConcurrentPatchAssertions.java | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
ActionService.patchAction(UUID id, ActionPatchRequest request, Long ifMatch, String idempotencyKey, String path) retourne IdempotentResult. action_planning partage la clé de l’action.

### Tests à implémenter
- [ ] Envoyer deux PATCH simultanés, même If-Match, clés et schedule.timeZone distincts. Exiger un 200 et un 412 sans erreur serveur. Vérifier une seule ligne conforme au gagnant, une révision supplémentaire et un seul audit UPDATE.
- [ ] Rejouer le gagnant avec corps, clé et If-Match initiaux. Vérifier la réponse initiale et l’absence de tout nouvel effet. Conserver les tests de titre concurrent et de modification séquentielle.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande sur la pile isolée du dépôt. Conserver tous les tests, assertions et références visuelles.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
```

Joindre preuves avant et après, rapports et limites. Après validation et relecture indépendante, renommer le prompt en task-034-done.md et les exemples en task-034-examples-done.http. Sinon laisser la tâche ouverte.

### Documentation
Vérifier et préciser si nécessaire le conflit de révision lors de la première planification dans `docs/guides/gestion-projets-actions.md`.

### Exemples d'API (si applicable)
`docs/stories/001/story/task-034-examples.http`

# Tâche #026 - Story #001 : Vérifier les bornes des chaînes de planification

## Objectif
Contrôler les limites du sous-objet schedule sans confondre état de l’action et état de planification (critère 2).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M18
- Fiche : [M18](../validation/2026-12-20-1405-494158b/M18.md) · P2 · à confirmer
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune

## Prompt
Commencer par un test de caractérisation avant toute correction. Si le risque est infirmé, restituer les preuves sans changement produit. Compléter la tâche 021. Sur PostgreSQL isolé, comparer 50 et 51 caractères ASCII pour chaque chaîne séparément, via POST et PATCH. Si une valeur excessive atteint la persistance, mutualiser la validation avant écriture sur les deux entrées. Respecter les valeurs facultatives et les règles existantes de validation. Éviter toute troncature.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/action/ ActionPlanningDTO.java, ActionCreateRequest.java, ActionPatchRequest.java, ActionResource.java | Examiner puis corriger si confirmé | Contrôler la validation imbriquée au regard des VARCHAR(50) de src/main/resources/db/migration/V1.2.0__actions.sql. |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java | Compléter | Automatiser les scénarios ci-dessous sur données isolées. |

### Signatures / Structures
ActionPlanningDTO(LocalDate localDate, String timeZone, String precision, String state) dans schedule des deux requêtes. Fournir Idempotency-Key et, pour PATCH, If-Match.

### Tests à implémenter
- [ ] Pour chaque champ et chaque méthode, attendre un refus client 4xx de validation à 51, aucun 500, aucune création ou modification d’action, de planification, de révision ou d’audit. Vérifier que la clé reste disponible.
- [ ] Réutiliser la clé refusée avec 50 caractères et le même If-Match sur PATCH. Attendre 201 puis 200 selon la méthode, relire la valeur complète et l’état indépendant. Tester un PATCH de titre sans schedule qui conserve la planification.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec PostgreSQL Dev Services isolé. Maintenir toutes les assertions existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
```

Joindre preuves avant et après, fichiers concernés et limites. Après validation et relecture indépendante par qa_robustesse, renommer le prompt en `task-026-done.md` et son exemple en `task-026-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter les limites de schedule et le refus client dans `docs/guides/gestion-projets-actions.md`. Aligner OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-026-examples.http`

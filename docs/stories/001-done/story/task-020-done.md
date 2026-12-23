# Tâche #020 - Story #001 : Signaler les conflits d’écritures simultanées

## Objectif
Signaler les conflits d’écritures simultanées.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M12
- Fiche : [M12](../validation/2026-12-20-1316-494158b/M12.md) · P1 · à confirmer
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Tâche #017
- Alignement sur les travaux terminés — 008.

Le contrôle de version avant écriture et @Version protègent la base mais aucun traitement explicite du conflit au flush n’est visible. Le test de création concurrente à clé identique ne vérifie pas ce statut HTTP.

## Prompt
Commencer par caractériser le risque. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, appliquer la correction suivante.

Conserver @Version. Si nécessaire, traiter le conflit optimiste au flush ou à la sortie transactionnelle après annulation complète, sans traduire les autres erreurs en 412.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/ pour les classes Java, action/ActionService.java:119–168 et project/ProjectService.java:87–120 | Examiner | Limiter la correction aux sources nécessaires |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java et project/ProjectResourceTest.java | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
patchAction(UUID, ActionPatchRequest, Long, String, String) et patchProject(UUID, ProjectPatchRequest, Long, String, String) retournent IdempotentResult.

### Tests à implémenter
Synchroniser deux PATCH de valeurs distinctes après lecture de la même révision, avec deux clés différentes. Répéter pour projet et action sur PostgreSQL isolé.

Utiliser une barrière bornée côté test après les lectures, sans temporisation arbitraire. Contrôler la valeur gagnante, son rejeu identique et une nouvelle écriture valide après le conflit.

- [ ] Obtenir un seul succès, un 412, une seule nouvelle révision et un seul audit de mise à jour. Vérifier la réutilisation normale de l’API après échec.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_robustesse, renommer en `task-020-done.md` et l’exemple en `task-020-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter le statut 412 lors de mises à jour concurrentes dans `docs/guides/gestion-projets-actions.md` si nécessaire. Aligner les annotations OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-020-examples.http`

# Tâche #017 - Story #001 : Soumettre les lectures à la passerelle

## Objectif
Soumettre les lectures à la passerelle.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : B04
- Fiche : [B04](../validation/2026-12-20-1316-494158b/B04.md) · P0 · à corriger
- Responsable : fix_droits
- Relecteur : qa_securite
- Dépend de : Aucune
- Alignement sur les travaux terminés — 003, 006 et 014.

Les GET vérifient le propriétaire du projet ou de l’action individuelle sans appeler SecurityGateway.enforce. La projection par projet ne filtre pas le propriétaire de l’action. Exigence explicite de la tâche 003 ligne 17 et de la spécification ligne 104. La politique locale permissive masque ce défaut.

## Prompt
Reproduire le défaut sur données isolées avant correction.

Vérifier read pour chaque ressource consultée, y compris projet et actions pour la liste imbriquée. Passer l’identité courante à findForProject et placer le filtre propriétaire hors du groupe OR. Conserver la jointure de planification et contrôler les appels internes des écritures et rejeux.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/ pour les classes Java, project/ProjectService.java:38–54, action/ActionService.java:49–58 et 247–251, action/ActionRepository.java:14–25 | Examiner | Limiter la correction aux sources nécessaires |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java et project/ProjectResourceTest.java | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
SecurityGateway.enforce(String resource, String operation), listProjects(), getProject(UUID), getAction(UUID), listActionsForProject(UUID, boolean).

### Tests à implémenter
Refuser read via AuthorizationService de test pour le propriétaire, puis interroger listes et détails. Avec lecture autorisée, préparer en fixture une action étrangère rattachée ou liée au projet local.

Simuler un refus de chaque droit séparément et attendre 403 sans DTO. Avec les droits, attendre 200 pour le propriétaire, 404 en détail étranger. Mesurer deux SELECT pour la liste et vérifier includeLinked vrai et faux.

- [ ] Refus sans données en cas de droit manquant. Aucune action étrangère dans les deux branches de la liste. Conserver les lectures légitimes, les refus de rejeu et les deux requêtes mesurées.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_securite, renommer en `task-017-done.md` et l’exemple en `task-017-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter les droits de lecture et les réponses 403 et 404 dans `docs/guides/gestion-projets-actions.md` si nécessaire. Aligner les annotations OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-017-examples.http`

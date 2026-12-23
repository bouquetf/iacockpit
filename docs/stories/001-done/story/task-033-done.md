# Tâche #033 - Story #001 : Refuser une liaison sans projet cible

## Objectif
Retourner 400 pour une cible absente ou nulle avant toute écriture. Critère 3.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M24
- Fiche : [M24](../validation/2026-12-20-1605-494158b/M24.md) · P2 · à corriger
- Responsable : `fix_backend` · Relecture : `qa_robustesse`
- Dépend de : Aucune

## Prompt
Caractériser les deux corps invalides sur une action accessible. Imposer la présence du champ dans le DTO validé par la ressource et dans OpenAPI. Préserver les contrôles de droits et de révision. Régénérer le client depuis la pile locale selon le guide et examiner aussi les fichiers non suivis.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/java/org/jaalon/iacockpit/action/ActionProjectLinkRequest.java et ActionResource.java, web/src/generated | Examiner | Limiter la correction à la cause confirmée. |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
ActionProjectLinkRequest(UUID projectId) avec contrainte @NotNull. POST /api/v1/actions/{id}/project-links avec If-Match courant et Idempotency-Key neuve.

### Tests à implémenter
- [ ] Pour {} puis {"projectId":null} sur deux jeux isolés, exiger 400, aucune liaison, aucun audit supplémentaire, clé libre et révision inchangée.
- [ ] Réutiliser chaque clé et révision avec un projet secondaire accessible. Vérifier 204 et un seul lien. Vérifier projectId requis dans le schéma et dans ActionProjectLinkRequest.ts.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande sur la pile isolée du dépôt. Conserver tous les tests, assertions et références visuelles.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
npm.cmd --prefix web run check
npm.cmd --prefix web test
```

Joindre preuves avant et après, rapports et limites. Après validation et relecture indépendante, renommer le prompt en task-033-done.md et les exemples en task-033-examples-done.http. Sinon laisser la tâche ouverte.

### Documentation
Vérifier et préciser si nécessaire la cible obligatoire et le retour 400 dans `docs/guides/gestion-projets-actions.md`.

### Exemples d'API (si applicable)
`docs/stories/001/story/task-033-examples.http`

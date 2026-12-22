# Tâche #003 - Story #001 : Créer et organiser les actions

## Objectif

Livrer le CRUD des actions, leur rattachement à un projet principal et leurs liens secondaires sans duplication, en réutilisant la passerelle, les droits, les révisions, l’idempotence et l’audit des tâches précédentes.

## Contexte

- Story #001 : `docs/stories/001/story.md`
- Dépend de : tâche #002
- Nécessaire pour : tâche #004
- Aligné sur : `docs/specification/specification.md` (modèle métier minimal et distinction action/échéance) et `docs/reference/specification-cockpit-local.md` (action stable, projet principal et liens secondaires)
- Les chemins REST, `ETag`/`If-Match`, erreurs et clés d’idempotence doivent rester compatibles avec le contrat établi dans la tâche #002.

## Prompt

Implémente les actions persistantes. Une action est une seule ressource stable ; les références depuis plusieurs projets sont des relations, jamais des copies. Toute lecture, liste, mutation et création de relation passe par la passerelle et vérifie les droits sur l’action et les projets concernés.

Ne réalise pas les vues Aujourd’hui/En attente, la revue du jour, le report, les récurrences, l’ordonnancement, les notifications ou l’historique détaillé des occurrences : ces parcours sont hors de cette tâche. Garde toutefois le modèle d’état d’action indépendant de la planification facultative : changer l’un ne change pas implicitement l’autre.

### Fichiers concernés

| Fichier | Action | Description |
|---------|--------|-------------|
| `src/main/java/org/jaalon/iacockpit/action/**` | Créer | Modèle d’action, planification facultative séparée, DTO, validation, dépôt, service et endpoints. |
| `src/main/java/org/jaalon/iacockpit/project/**` | Modifier | Projection des actions principales et liées dans un projet, sans dupliquer l’action. |
| `src/main/java/org/jaalon/iacockpit/gateway/**` | Modifier | Contrôles de droits et de révision pour les actions et les relations projet-action. |
| `src/main/java/org/jaalon/iacockpit/audit/**` | Modifier | Événements pour les mutations d’action et la création/suppression d’un lien secondaire. |
| `src/main/resources/db/migration/V*__actions.sql` | Créer | Tables/actions, planification distincte, liens secondaires, contraintes d’unicité et index. |
| `src/test/java/org/jaalon/iacockpit/action/**` | Créer | Tests unitaires des états/transitions/liens et tests API/PostgreSQL de droits et d’idempotence. |
| `docs/stories/001/story/task-003-examples.http` | Créer | Parcours HTTP action, modification de statut et lien secondaire. |
| `docs/guides/gestion-projets-actions.md` | Modifier | Compléter le guide avec la gestion des actions, les liens secondaires et leur comportement. |

### Signatures / Structures

- `Action` : `id: UUID`, `title`, `description` facultative, `state`, `primaryProjectId` facultatif, `revision` et horodatages. L’identifiant est créé une seule fois côté serveur.
- Valeurs minimales de `ActionState` : `OPEN`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`. État initial `OPEN`; transitions autorisées : `OPEN -> IN_PROGRESS|COMPLETED|CANCELLED`, `IN_PROGRESS -> OPEN|COMPLETED|CANCELLED`; `COMPLETED` et `CANCELLED` sont terminaux dans cette story.
- Modéliser la planification facultative dans un objet/table distinct de `Action` (date locale, fuseau, précision et statut propre). Les champs de planification ne déterminent jamais `ActionState`, et inversement. Garder au plus la planification courante dans ce lot ; aucun moteur de report/historique d’occurrences n’est demandé ici.
- Endpoints : `POST /api/v1/actions`, `GET /api/v1/actions/{actionId}`, `PATCH /api/v1/actions/{actionId}` et `GET /api/v1/projects/{projectId}/actions?includeLinked=true`.
- Créer/supprimer un lien secondaire via `POST /api/v1/actions/{actionId}/project-links` et `DELETE /api/v1/actions/{actionId}/project-links/{projectId}`. Les liens ne remplacent pas le projet principal, ne permettent pas de l’ajouter deux fois et ne créent pas un nouvel UUID d’action.
- Toutes les commandes d’écriture exigent `Idempotency-Key`; les modifications d’action et de lien exigent `If-Match` sur la révision de l’action. L’ajout/suppression d’un lien incrémente cette révision et produit un événement d’audit dans la même transaction.
- L’énumération des actions d’un projet renvoie une seule fois chaque action visible ; un lien secondaire vers un projet inaccessible ne doit ni exposer ce projet ni rendre l’action visible à travers lui.
- Utiliser l’identité serveur et les mêmes règles/erreurs du gateway projet ; le client ne peut choisir ni l’acteur ni le propriétaire.

### Tests à implémenter

- Tests unitaires : création avec état initial, validation des données, transitions autorisées et refus des transitions depuis un état terminal.
- Tests unitaires : la modification de la planification facultative n’altère pas l’état de l’action et la modification de l’état n’altère pas implicitement la planification.
- Tests d’intégration : création, consultation et modification d’action avec et sans projet principal ; identifiant stable et révision incrémentée.
- Tests d’intégration : ajouter un lien secondaire, lire l’action dans deux projets avec le même UUID, vérifier une seule occurrence par résultat, supprimer le lien sans supprimer l’action.
- Tester l’interdiction d’ajouter deux fois le même lien, les droits sur l’action et le projet cible, ainsi que l’absence d’exposition d’une action par un projet inaccessible.
- Tester rejeu idempotent et conflit de révision sur l’action et sur les liens ; audit atomique de chaque commande réussie, aucun nouvel audit au rejeu.

### Critère de fin — tests verts (obligatoire)

Depuis la racine du dépôt :

1. `.\gradlew.bat test`
2. `docker compose config --quiet`
3. `docker compose up --build --wait`, puis exécuter toutes les requêtes de `task-003-examples.http` contre `http://localhost:8080` et vérifier l’UUID commun dans les deux contextes projet.
4. Aucun test désactivé/supprimé ; les tests des projets restent verts.
5. Après validation, renommer `task-003.md` en `task-003-done.md` et `task-003-examples.http` en `task-003-examples-done.http`. Ne pas renommer en cas d’échec.

### Documentation

Compléter `docs/guides/gestion-projets-actions.md` pour expliquer l’état d’une action indépendamment de sa planification, le projet principal, les liens secondaires et les commandes API. Mettre à jour le contrat OpenAPI automatiquement à partir des ressources REST.

### Exemples d'API

`docs/stories/001/story/task-003-examples.http`

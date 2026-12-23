# Tâche #002 - Story #001 : Créer et gérer les projets

## Objectif

Livrer la création, la consultation, la modification et le cycle de vie minimal des projets via la passerelle, avec droits, révisions, idempotence et audit transactionnel.

## Contexte

- Story #001 : `docs/stories/001/story.md`
- Dépend de : tâche #001
- Nécessaire pour : tâches #003 et #004
- Aligné sur : `docs/specification/specification.md` (MVP, modèle métier minimal) et `docs/reference/specification-cockpit-local.md` (UC-06, droits, historique et concurrence)
- Contrat partagé pour les tâches #002/#003 : endpoints sous `/api/v1`, UUID générés côté serveur, `ETag` de révision, `If-Match` obligatoire à la modification, et `Idempotency-Key` obligatoire sur chaque commande d’écriture.

## Prompt

Implémente les projets dans PostgreSQL et expose toutes les opérations via le point d’entrée passerelle livré par la tâche #001. N’accepte jamais une identité ou un rôle fourni librement par le client. En mono-utilisateur, associe chaque projet à l’acteur local serveur ; garde les vérifications de droits actives et testables avec un acteur sans accès.

### Fichiers concernés

| Fichier | Action | Description |
|---------|--------|-------------|
| `src/main/java/org/jaalon/iacockpit/project/**` | Créer | Modèle, DTO, validation, dépôt, service applicatif et endpoints des projets. |
| `src/main/java/org/jaalon/iacockpit/gateway/**` | Modifier | Brancher les opérations projet sur les contrôles d’identité, de droits, de révision et d’idempotence. |
| `src/main/java/org/jaalon/iacockpit/audit/**` | Créer/modifier | Persister les événements d’audit dans la même transaction que chaque écriture projet. |
| `src/main/resources/db/migration/V*__projects.sql` | Créer | Tables, contraintes, index et stockage durable des clés d’idempotence nécessaires aux projets. |
| `src/test/java/org/jaalon/iacockpit/project/**` | Créer | Tests unitaires et tests Quarkus/PostgreSQL d’API, droits et garanties d’écriture. |
| `docs/stories/001/story/task-002-examples.http` | Créer | Parcours HTTP manuel du CRUD projet et des préconditions de révision. |
| `docs/guides/gestion-projets-actions.md` | Créer | Guide utilisateur/API initial pour créer, retrouver et modifier un projet. La tâche #003 le complétera pour les actions. |

### Signatures / Structures

- Modèle `Project` : `id: UUID`, `name`, `description` facultative, `status`, `revision`, horodatages et acteur propriétaire interne. Ne jamais accepter `id`, `owner` ou `actor` de façon à usurper leur valeur côté client.
- Valeurs minimales de `ProjectStatus` : `INCUBATION`, `ACTIVE`, `PAUSED`, `CLOSED`. Autoriser les transitions `INCUBATION -> ACTIVE|CLOSED`, `ACTIVE -> PAUSED|CLOSED`, `PAUSED -> ACTIVE|CLOSED`; `CLOSED` est terminal dans cette story.
- Endpoints : `GET /api/v1/projects`, `POST /api/v1/projects`, `GET /api/v1/projects/{projectId}` et `PATCH /api/v1/projects/{projectId}`. Les listes ne doivent retourner que les projets visibles par l’acteur.
- `POST` reçoit `Idempotency-Key` et retourne `201`, l’UUID attribué, `Location` et `ETag: "<revision>"`. Les `GET` retournent aussi l’ETag.
- `PATCH` reçoit `If-Match: "<revision>"` et `Idempotency-Key`. Révision obsolète : `412 Precondition Failed`, aucune modification ; précondition absente : `428 Precondition Required`.
- Une clé rejouée avec la même commande retourne le résultat initial sans nouvelle écriture ni audit. La même clé avec une commande différente retourne `409 Conflict`. Persister la clé et le résultat assez longtemps pour garantir un rejeu après redémarrage.
- Écrire la ressource, incrémenter sa révision, enregistrer l’acteur local, l’horodatage, l’objet/opération et les valeurs pertinentes avant/après dans le journal d’audit, et enregistrer le résultat idempotent dans une transaction atomique.
- Les refus d’accès ne divulguent pas le contenu du projet. Les violations d’état et de validation ont une réponse `application/problem+json` stable et documentée dans OpenAPI.

### Tests à implémenter

- Création puis liste/lecture/modification d’un projet ; identité stable, valeurs et révision incrémentée après modification.
- Vérifier transitions de statut valides et refus d’une transition depuis `CLOSED`.
- Vérifier droits sur création, liste, lecture et modification ; un second acteur ne peut ni découvrir le projet dans la liste ni le modifier.
- Vérifier audit conforme après création/modification, absence d’événement supplémentaire au rejeu idempotent, et persistance de la clé/idempotence.
- Vérifier rejeu identique sans doublon, réutilisation de la clé avec un payload différent (`409`), et deux modifications avec la même révision : la première réussit, la seconde échoue (`412`) sans écraser les données.
- Vérifier `428` si `If-Match` manque et contrôler l’ETag retourné sur lecture et écriture.

### Critère de fin — tests verts (obligatoire)

Depuis la racine du dépôt :

1. `.\gradlew.bat test`
2. `docker compose config --quiet`
3. `docker compose up --build --wait`, puis exécuter les requêtes de `task-002-examples.http` contre `http://localhost:8080` et vérifier les statuts/révisions indiqués.
4. Aucun test désactivé/supprimé ; la migration, l’API OpenAPI et les tests existants restent verts.
5. Après succès des tests, renommer `task-002.md` en `task-002-done.md` et `task-002-examples.http` en `task-002-examples-done.http`. Ne pas renommer en cas d’échec.

### Documentation

Compléter `docs/guides/gestion-projets-actions.md` avec le cycle de vie, les droits appliqués, la gestion d’un conflit de révision et les commandes de démarrage local. Le contrat projet doit être visible dans OpenAPI.

### Exemples d'API

`docs/stories/001/story/task-002-examples.http`

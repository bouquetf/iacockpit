# Actions historiques et reprise des données

Pour la [story 033](story.md), une modification depuis le projet secondaire reste visible depuis le projet principal avec le même identifiant et la même planification. Après une réponse perdue, le rejeu autorisé restitue la révision déjà enregistrée sans créer de seconde action ni doubler le journal.

## Contrat et dépendances

`legacy-actions` porte les entités, dépôts, DTO, service et routes de `/api/v1/actions`. Il dépend de `foundation` et de `infrastructure`. Ce dernier rassemble le contrôle de révision, les erreurs, le journal, le rejeu et `SecurityGateway`, et dépend de `foundation` et de `gateway`. Le serveur assemble les modules et conserve `GET /api/v1/projects/{projectId}/actions`. Le noyau ne dépend d'aucune classe d'action.

Le service projet implémente `ProjectReferences.requireAccessible(UUID)` et renvoie un `ProjectRef` avec identifiant et révision. La formule SQL existante lit aussi `projects.owner_id` pour contrôler le projet principal dans le même instantané que l'action. Cette dépendance au schéma reste à préserver lors de la migration. Les listes chargent la planification avec les actions et incluent les liens secondaires uniquement avec `includeLinked=true`.

## Inventaire PostgreSQL

Les [migrations V1.0.0 à V1.4.0](../../../src/main/resources/db/migration) restent inchangées. Les sept tables existantes restent la seule source active. Garder les valeurs nulles, les révisions réelles, les dates locales et les instants avec leur précision.

| Table | Champs à conserver | Relations et contraintes |
| --- | --- | --- |
| `projects` | `id`, `name`, `description`, `status`, `revision`, `owner_id`, `created_at`, `updated_at` | Projet référencé par UUID, propriétaire à contrôler même au rejeu. |
| `actions` | `id`, `title`, `description`, `state`, `primary_project_id`, `revision`, `owner_id`, `created_at`, `updated_at` | UUID unique. Projet principal facultatif vers `projects.id`. La révision fournit l'ETag. |
| `action_planning` | `action_id`, `planned_date`, `timezone`, `precision`, `status`, `created_at`, `updated_at` | Zéro ou une ligne par action, clé primaire et étrangère avec suppression en cascade. Les quatre valeurs métier correspondent à `schedule.localDate`, `timeZone`, `precision` et `state`. Une ligne vide se distingue d'une planification absente. |
| `action_project_links` | `action_id`, `project_id`, `created_at` | Clé composée, deux clés étrangères avec suppression en cascade. Un projet secondaire ne peut devenir principal tant que son lien existe. |
| `idempotency_keys` | `key`, `actor_id`, `method`, `path`, `request_hash`, `response_status`, `response_body`, `response_headers`, `created_at` | Clé unique, réponse et en-têtes conservés. Les anciennes clés sans acteur restent réservées. Préserver la lecture des réponses sans en-têtes historiques. |
| `audit_log` | `id`, `timestamp`, `actor_id`, `action`, `resource`, `details` | Conserver l'ordre, la séquence et la référence logique `action/{uuid}`. |
| `mutation_events` | `resource_kind`, `resource_id`, `revision`, `operation`, `occurred_at` | Les trois premiers champs forment la clé. Pour `ACTION`, conserver `CREATE`, `UPDATE`, `LINK_ADDED` et `LINK_REMOVED` à leurs révisions. |

`OPEN` et `IN_PROGRESS` peuvent passer de l'un à l'autre ou à un état terminal. `COMPLETED` et `CANCELLED` sont terminaux. Une modification sans changement d'état reste possible. L'ajout ou la suppression d'un lien fait avancer la révision de l'action.

## Preuves locales sur 7fba426

- Avant extraction, `gradlew :legacy-actions:classes` échoue avec le code 1. Après extraction, `gradlew verifyModules test --tests "*ActionResourceTest" quarkusBuild checkstyleMain checkstyleTest --max-workers=3` réussit avec le JDK 25.0.5.1 et Gradle 9.9.4. Les 49 cas passent, dont les refus après révocation et les lectures en deux requêtes pour 1, 10 et 100 liens. Voir `build/033-rerun.log`.
- Sur PostgreSQL 17 jetable et le port HTTP 18033, créer deux projets, une action planifiée et un lien avec le binaire initial. Relancer le candidat sur cette base, rejouer création et liaison, puis modifier le titre et passer de `OPEN` à `IN_PROGRESS`. Rejouer le PATCH avec la même clé et le même If-Match avant et après redémarrage. Comparer les deux listes, l'action directe, les réponses et les sept tables. Les instantanés `build/033-before.json` et `033-upgraded.json` sont égaux, de même que `033-edited.json` et `033-replayed.json`. La révision passe de 1 à 2. Le journal, les événements et les clés passent chacun de quatre à cinq lignes, avec une seule action, une planification et un lien.
- `python -B tools/verify_modules.py build/reference033 --self-test` confirme OpenAPI et neuf ressources identiques. Le client TypeScript régénéré avec OpenAPI Generator 7.28.0 est identique après normalisation CRLF/LF. Le parcours Chromium au clavier depuis le projet secondaire avec axe réussit. Voir `build/033-comparison.log` et `build/033-retest.log`.
- `python -B tools/workflow.py --story 033` retourne 0 avec un avertissement de correspondance NFR historique. Se référer au [protocole](non-fonctionnel.md). Quarkus signale le package `gateway` partagé entre serveur et infrastructure, ainsi que `action` et `audit` en test. Conserver un seul module d'infrastructure lors de la composition avec #032. Le retour au binaire initial ne requiert aucune conversion du schéma. Les scénarios de déploiement de #028 restent séparés.

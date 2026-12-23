# Tâche #008 - Story #001 : Garantir la réponse initiale des commandes idempotentes

## Objectif

Après autorisation, restituer le résultat initial pour une commande identique, même après une modification ultérieure. Répondre 409 si la cible, la méthode ou le contenu diffèrent.

## Contexte

- [Story #001](../story.md) · [Fiche B02 M03](../validation/2026-12-20-1110-494158b/B02.md) · P0
- Constats : B02 M03
- Dépend de : Tâche #006
- Responsable : `fix_backend` · Relecture : `qa_robustesse`
- Alignement sur la tâche #002, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — PATCH avec une clé neuve et révision valide, puis même clé et même contenu, puis même clé et titre différent. Les deux rejeux ont retourné 500. Hibernate signale Action.planning hors session. M03 concerne la vérification divergente des commandes entre services.

## Prompt

Après contrôle des droits, comparer méthode, cible et commande. Stocker de façon atomique une représentation sérialisable du résultat confirmé avec révision effective. Restituer ce résultat sans recharger une entité détachée. Traiter les courses sur clé et préserver les clés déjà persistées.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyService.java` | Examiner et adapter | IdempotencyService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyKey.java` | Examiner et adapter | IdempotencyKey.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionService.java` | Examiner et adapter | ActionService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionResource.java` | Examiner et adapter | ActionResource.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/project/ProjectService.java` | Examiner et adapter | ProjectService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/project/ProjectResource.java` | Examiner et adapter | ProjectResource.java et son contrat avec les appelants |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Compléter | Vérifier le contrat réel sur PostgreSQL |
| `src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java` | Compléter | Vérifier la parité des droits et rejeux projet |

### Signatures / Structures

Réutiliser IdempotentResult<T> si adapté. Conserver statut, ETag, Location et corps initial, y compris 204 sans corps. Distinguer conflit de clé 409, précondition périmée 412 et absente 428.

### Tests à implémenter

Rejouer POST, PATCH et liens à l’identique après une autre modification puis après redémarrage. Vérifier 409 pour cible ou contenu divergent, course sur clé, unicité des données et de l’audit. Aucune erreur 500 liée à Action.planning.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-008.md` en `task-008-done.md` et `task-008-examples.http` en `task-008-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser le contrat de rejeu et les codes de conflit.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-008-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

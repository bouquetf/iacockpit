# Tâche #006 - Story #001 : Vérifier les droits sur les commandes rejouées

## Objectif

Vérifier identité serveur et autorisations sur action et projets avant toute restitution. Ne jamais exposer le résultat de l’autre acteur.

## Contexte

- [Story #001](../story.md) · [Fiche M01](../validation/2026-12-20-1110-494158b/M01.md) · P0
- Constats : M01
- Dépend de : Tâche #003
- Responsable : `fix_droits` · Relecture : `qa_securite`
- Alignement sur la tâche #003, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — En test d’intégration, créer sous un acteur autorisé puis rejouer avec un acteur sans accès et après retrait des droits. La lecture statique montre un retour anticipé avant la passerelle. Aucun accès indu n’a été démontré à l’exécution.

## Prompt

Reproduire le risque en intégration avec deux acteurs fournis côté serveur. Si confirmé, faire vérifier à la passerelle chaque opération avant de divulguer une réponse mémorisée, y compris en cas de retrait de droits. Préserver les données existantes par une migration additive si la portée de la clé change.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/gateway/SecurityGateway.java` | Examiner et adapter | SecurityGateway.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/project/ProjectService.java` | Examiner et adapter | ProjectService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionService.java` | Examiner et adapter | ActionService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyService.java` | Examiner et adapter | IdempotencyService.java et son contrat avec les appelants |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Compléter | Vérifier le contrat réel sur PostgreSQL |
| `src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java` | Compléter | Vérifier la parité des droits et rejeux projet |

### Signatures / Structures

Utiliser l’identité ActorProvider et les droits sur la ressource et les projets liés. Ne pas accepter d’identité dans le DTO. Distinguer refus et rejeu valide.

### Tests à implémenter

Après une création autorisée, vérifier le refus d’un autre acteur et de l’acteur initial privé de ses droits. Couvrir PATCH, ajout et retrait de lien. Vérifier absence de corps métier, d’écriture et d’audit de succès supplémentaire.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-006.md` en `task-006-done.md` et `task-006-examples.http` en `task-006-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser la portée des clés et les refus attendus.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-006-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

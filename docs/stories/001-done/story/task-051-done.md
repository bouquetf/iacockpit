# Tâche #051 - Story #001 : Refuser les révisions mal formées

## Objectif
Empêcher une mutation fondée sur une révision syntaxiquement invalide (C4).

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M29
- Fiche : [M29](../validation/20261220-214216-0aba098/M29.md) — P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Hypothèse de départ — révision 0aba098 avec travail local. Vérifier les écarts avant intervention.

## Prompt
Reproduire le PATCH accepté à tort après douze modifications distinctes. Partager une analyse stricte des révisions entre les deux ressources et les opérations sur liens, sans changer les formes valides utilisées par les consommateurs.
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, tests, exemples et commits. Conserver les preuves avant et après. Si le risque est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/action/ActionResource.java` | Modifier si nécessaire | Empêcher une mutation fondée sur une révision syntaxiquement invalide (C4). |
| `src/main/java/org/jaalon/iacockpit/project/ProjectResource.java` | Modifier si nécessaire | Empêcher une mutation fondée sur une révision syntaxiquement invalide (C4). |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Modifier si nécessaire | Vérifier les cas ci-dessous |
| `src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java` | Modifier si nécessaire | Vérifier les cas ci-dessous |

### Signatures / Structures
Long parseRevision(String ifMatch), patch, addLink et removeLink.

### Tests à implémenter
À révision 12, envoyer `If-Match: "1"2"` avec clé neuve. Attendre 400, contenu et révision inchangés, aucun nouvel audit sur chaque opération. Vérifier 428 si absent, 412 si périmé, 200 ou 204 pour une commande valide.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine sous Windows avec Java 21, Node et dépendances web installées, exécuter les contrôles suivants. `.\gradlew.bat test --tests '*ResourceTest'`, puis `.\gradlew.bat build --warning-mode all`.
2. Zéro erreur ou avertissement, y compris au profil IntelliJ du dépôt. Aucun test désactivé ou supprimé. Livrer ensemble changement et tests.
3. Après validation et relecture indépendante uniquement, renommer en `task-051-done.md` et `task-051-examples-done.http`.

### Documentation
Consigner le résultat et les limites en français pour story-docs à la livraison. Vérifier la cohérence de `docs/guides/gestion-projets-actions.md` avec le comportement observé.

### Exemples d'API (si applicable)
`docs/stories/001/story/task-051-examples.http` sur environnement isolé uniquement.

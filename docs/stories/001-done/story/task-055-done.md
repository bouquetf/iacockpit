# Tâche #055 - Story #001 : Tester les liens et la planification hors Quarkus

## Objectif
Isoler les invariants de liaison et l’indépendance de l’état et de la planification (C2 et C3).

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M33
- Fiche : [M33](../validation/20261220-214216-0aba098/M33.md) — P2
- Responsable : fix_backend
- Relecteur : qa_couverture
- Dépend de : Aucune
- Hypothèse de départ — révision 0aba098 avec travail local. Vérifier les écarts avant intervention.

## Prompt
Compléter les tests unitaires Java seuls. S’appuyer sur les cas de ActionResourceTest aux lignes 708 et 856. Exécuter le vrai service avec collaborateurs simulés, sans recopier la logique métier, sans base ni démarrage Quarkus.
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, tests, exemples et commits. Conserver les preuves avant et après. Si le risque est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `src/test/java/org/jaalon/iacockpit/action/ActionServiceTest.java` | Créer | Vérifier les cas ci-dessous |

### Signatures / Structures
ActionService.addProjectLink(UUID, UUID, Long, String, String), patchAction(UUID, ActionPatchRequest, Long, String, String).

### Tests à implémenter
Créer un lien secondaire valide. Refuser le principal comme cible secondaire sans mutation, audit ou incrément de révision. Modifier ensuite le planning seul et vérifier l’état intact, puis modifier seulement l’état et vérifier le planning intact.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine sous Windows avec Java 21, Node et dépendances web installées, exécuter les contrôles suivants. `.\gradlew.bat test --tests '*ActionServiceTest'`, puis `.\gradlew.bat build --warning-mode all`.
2. Zéro erreur ou avertissement, y compris au profil IntelliJ du dépôt. Aucun test désactivé ou supprimé. Livrer ensemble changement et tests.
3. Après validation et relecture indépendante uniquement, renommer en `task-055-done.md`.

### Documentation
Consigner le résultat et les limites en français pour story-docs à la livraison. Vérifier la cohérence de `docs/guides/gestion-projets-actions.md` avec le comportement observé.

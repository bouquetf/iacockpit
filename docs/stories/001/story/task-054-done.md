# Tâche #054 - Story #001 : Vérifier les identités et états visibles après recharge

## Objectif
Faire échouer le scénario de persistance si une identité est cachée ou si le second état change (C1 à C3).

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M32
- Fiche : [M32](../validation/20261220-214216-0aba098/M32.md) — P2
- Responsable : fix_interface
- Relecteur : qa_couverture
- Dépend de : Aucune
- Hypothèse de départ — révision 0aba098 avec travail local. Vérifier les écarts avant intervention.

## Prompt
Renforcer uniquement le test Playwright de la ligne 95 avec deux projets et deux actions réelles. Relever les identités visibles et les états avant modification. Utiliser rôles et noms accessibles, sans réduire la preuve aux attributs techniques.
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, tests, exemples et commits. Conserver les preuves avant et après. Si le risque est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `web/tests/e2e/workflow.test.ts` | Modifier si nécessaire | Vérifier les cas ci-dessous |

### Signatures / Structures
p1Name, p2Name, action1Id, action2Id, getByRole, toBeVisible, toHaveCount.

### Tests à implémenter
Modifier la première action vers IN_PROGRESS, recharger et resélectionner les deux projets. Vérifier les UUID visibles inchangés, les deux états attendus et une occurrence de chaque action dans le contexte lié. Démontrer sur données simulées séparées que masquer un identifiant ou altérer le second état ferait échouer les assertions.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine sous Windows avec Java 21, Node et dépendances web installées, Docker disponible, exécuter les contrôles suivants. `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test`, `npm.cmd --prefix web run build`, puis `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` sur la pile Docker isolée, sans modifier les références visuelles.
2. Zéro erreur ou avertissement, y compris au profil IntelliJ du dépôt. Aucun test désactivé ou supprimé. Livrer ensemble changement et tests.
3. Après validation et relecture indépendante uniquement, renommer en `task-054-done.md`.

### Documentation
Consigner le résultat et les limites en français pour story-docs à la livraison. Vérifier la cohérence de `docs/guides/gestion-projets-actions.md` avec le comportement observé.

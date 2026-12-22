# Tâche #053 - Story #001 : Reprendre une liaison après perte de réponse

## Objectif
Confirmer une seule liaison après perte de la réponse serveur (C5 et C6).

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M31
- Fiche : [M31](../validation/20261220-214216-0aba098/M31.md) — P2
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Hypothèse de départ — révision 0aba098 avec travail local. Vérifier les écarts avant intervention.

## Prompt
Mesurer d’abord dans Chromium la clé et la révision des deux soumissions. Intercepter la réponse après validation réelle du serveur, puis couper son retour au navigateur. Si confirmé, conserver la clé de la commande incertaine strictement identique, à la manière des créations de la tâche #028. Préserver le brouillon et le focus.
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, tests, exemples et commits. Conserver les preuves avant et après. Si le risque est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `web/src/components/ActionForm.tsx` | Modifier si nécessaire | Confirmer une seule liaison après perte de la réponse serveur (C5 et C6). |
| `web/tests/action-form.test.tsx` | Modifier si nécessaire | Vérifier les cas ci-dessous |
| `web/tests/e2e/ui.test.ts` | Modifier si nécessaire | Vérifier les cas ci-dessous |

### Signatures / Structures
linkMutation, apiV1ActionsIdProjectLinksPost, actionProjectLinkRequest.projectId, ifMatch.

### Tests à implémenter
Depuis A, lier vers B, perdre le 204 puis réessayer au clavier. Attendre un seul audit, un lien unique, un 204 rejoué et une confirmation accessible. Vérifier à 320 px la navigation et la reprise. Changer la cible vers C doit renouveler la clé. Ne pas annoncer de succès avant confirmation.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine sous Windows avec Java 21, Node et dépendances web installées, Docker disponible, exécuter les contrôles suivants. `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test`, `npm.cmd --prefix web run build`, puis `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` sur la pile Docker isolée, sans modifier les références visuelles.
2. Zéro erreur ou avertissement, y compris au profil IntelliJ du dépôt. Aucun test désactivé ou supprimé. Livrer ensemble changement et tests.
3. Après validation et relecture indépendante uniquement, renommer en `task-053-done.md` et `task-053-examples-done.http`.

### Documentation
Consigner le résultat et les limites en français pour story-docs à la livraison. Vérifier la cohérence de `docs/guides/gestion-projets-actions.md` avec le comportement observé.

### Exemples d'API (si applicable)
`docs/stories/001/story/task-053-examples.http` sur environnement isolé uniquement.

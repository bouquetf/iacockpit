# Tâche #044 - Story #001 : Vérifier les composants et tests web

## Objectif
Vérifier les composants et tests web et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B11
- Fiche : [B11](../validation/2026-12-20-2006-0aba098/B11.md) — P1
- Responsable : fix_interface
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Isoler la résolution Vite et ESLint des promesses ignorées et imports signalés. Vérifier le traitement des erreurs différées et des invalidations avant toute simplification. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx:8, web/src/components/ProjectEditor.tsx, web/tests, web/index.html et web/eslint.config.js | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
isConfirmed(value: unknown, id: string): value is ActionDTO et invalidateQueries.

### Tests à implémenter
Retarder une réponse puis simuler un refus. Le brouillon reste intact sans succès prématuré. Une confirmation valide actualise la liste une seule fois.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `npm.cmd --prefix web run check`
- `npm.cmd --prefix web run lint`
- `npm.cmd --prefix web test`
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

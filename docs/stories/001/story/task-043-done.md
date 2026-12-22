# Tâche #043 - Story #001 : Générer le client TypeScript sans diagnostic

## Objectif
Générer le client TypeScript sans diagnostic et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B10
- Fiche : [B10](../validation/2026-12-20-2006-0aba098/B10.md) — P1
- Responsable : fix_contrat
- Relecteur : qa_regression
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Comparer deux générations en copies isolées avec OPENAPI_URL pointant sur le schéma jetable. Corriger les entrées, options ou modèles, sans éditer le résultat à la main. Contrôler les imports, exports et espaces finaux. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/scripts/generate-api.mjs, web/openapitools.json et web/src/generated | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
typescript-fetch, ifMatch: string sur les deux PATCH, le POST et le DELETE de liaison.

### Tests à implémenter
Comparer les deux arbres octet par octet. Sans ifMatch les quatre mutations doivent échouer à la compilation et répondre 428 en HTTP. Avec ETag courant attendre 200 ou 204. Les créations restent possibles sans révision.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `npm.cmd --prefix web run check`
- `npm.cmd --prefix web run lint`
- `npm.cmd --prefix web test`
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

### Exemples d'API
`docs/stories/001/story/task-043-examples.http` sur instance de test isolée avec projet existant et clé de test unique. Reporter l’ETag complet du GET dans projectETag.

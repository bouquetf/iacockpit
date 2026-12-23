# Tâche #049 - Story #001 : Éliminer la dépréciation de whatwg-encoding

## Objectif
Éliminer la dépréciation de whatwg-encoding et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B16
- Fiche : [B16](../validation/2026-12-20-2006-0aba098/B16.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Aucune
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Relever la chaîne avec `npm.cmd --prefix web explain whatwg-encoding`. Choisir une version compatible de la dépendance directe et régénérer le verrou via npm. Sur copie jetable exécuter `npm.cmd --prefix web ci`. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/package.json, web/package-lock.json:4838,6879 et Dockerfile:7 | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
jsdom 23.2.0 et whatwg-encoding 3.1.1.

### Tests à implémenter
Reproduire la dépréciation sur le verrou initial puis vérifier son absence après installation propre. Contrôler le rendu DOM et les scénarios d’erreur sans perte de tests.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `npm.cmd --prefix web run check`
- `npm.cmd --prefix web run lint`
- `npm.cmd --prefix web test`
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`

Comparer les journaux npm avant et après sur environnement isolé. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

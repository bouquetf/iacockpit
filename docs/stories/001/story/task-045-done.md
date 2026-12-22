# Tâche #045 - Story #001 : Décrire les tâches de construction web

## Objectif
Décrire les tâches de construction web et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B12
- Fiche : [B12](../validation/2026-12-20-2006-0aba098/B12.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Vérifier les descriptions manquantes puis les renseigner en anglais sans changer la chaîne de dépendances. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| build.gradle.kts | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
buildWeb de type Exec, copyWeb de type Copy, processResources.

### Tests à implémenter
Vérifier les deux descriptions avec `.\gradlew.bat tasks --all` et la chaîne avec `.\gradlew.bat processResources --dry-run`. Supprimer une description sur copie et vérifier le retour du diagnostic.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

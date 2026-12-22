# Tâche #041 - Story #001 : Résoudre la DTD Checkstyle

## Objectif
Résoudre la DTD Checkstyle et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B08
- Fiche : [B08](../validation/2026-12-20-2006-0aba098/B08.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Comparer le catalogue local et les déclarations XML avec Checkstyle 10.26.1 avant de traiter les 19 erreurs IDE. Préserver les seuils à zéro. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| config/checkstyle/checkstyle.xml:2–4 | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
DTD configuration_1_3.dtd et module Checker.

### Tests à implémenter
Vérifier le XML valide puis introduire sur copie un élément inconnu qui doit rester signalé.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

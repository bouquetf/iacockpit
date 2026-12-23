# Tâche #047 - Story #001 : Lever les alertes dans les assertions Java

## Objectif
Lever les alertes dans les assertions Java et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B14
- Fiche : [B14](../validation/2026-12-20-2006-0aba098/B14.md) — P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Caractériser les huit alertes sur nullabilité, typage, ressources et SQL. Préserver la propriété des ressources partagées et les assertions existantes. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/test/java/org/jaalon/iacockpit avec InputValidationAssertions.java, gateway/ReplayAssertions.java, action/ActionResourceTest.java et project/ProjectResourceTest.java | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
SessionFactory gérée, collections typées et paramètres SQL.

### Tests à implémenter
Vérifier lecture autorisée, refus 403, révision périmée 412, rollback sans audit résiduel et rejeu sans doublon. Une seconde lecture doit rester possible.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

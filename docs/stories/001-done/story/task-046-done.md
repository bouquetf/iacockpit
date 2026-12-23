# Tâche #046 - Story #001 : Vérifier la résolution Quarkus et PostgreSQL

## Objectif
Vérifier la résolution Quarkus et PostgreSQL et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B13
- Fiche : [B13](../validation/2026-12-20-2006-0aba098/B13.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Comparer entités et schéma PostgreSQL jetable avec le dialecte et les modules Quarkus de l’IDE. Isoler V9.9.9__fix_h2.sql non suivie et ne connecter aucune base utilisateur. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/resources/db/migration, src/main/java/org/jaalon/iacockpit et src/test/java/org/jaalon/iacockpit/core/db/FlywayMigrationTest.java | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
Flyway V1.0.0 à V1.3.0, entité ActionPlanning et injection CDI.

### Tests à implémenter
Vérifier la migration complète et la résolution de action_planning. Tester une colonne inconnue sur copie, qui doit être signalée.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

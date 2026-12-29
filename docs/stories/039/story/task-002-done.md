# Tâche #002 - Story #039 - Vérifier la compatibilité du schéma InputProblem

## Objectif

C2 et non-régression des API projet et action. Deux échecs XML sur le même contrôle ligne 125. Le schéma déclare désormais errors en plus de type, title, status et detail. La comparaison exacte échoue avant la vérification des champs obligatoires. Le JSON historique à quatre clés reste attendu. Aucun défaut de sérialisation démontré sur ce candidat.

## Contexte

- NFR: NFR-Q-009
- [Story 039](../story.md), [fiche B01](../validation/20261229-121449-7700bd5/B01.md), [qualité](../qualite.md)
- Constats : B01
- Dépend de : Aucune
- Priorité : P1
- Responsable : fix_contrat
- Relecteur : qa_regression

## Prompt

Lire AGENTS.md et CONTRIBUTING.md. Confirmer la cause sur le candidat courant, limiter les changements aux tests en anglais, préserver les travaux existants. Aucun commit ni publication. Si un défaut produit apparaît, le documenter séparément.

### Fichiers concernés

Sous src/test/java/org/jaalon/iacockpit, InputValidationAssertions.java:115–143, action/ActionResourceTest.java:530 et project/ProjectResourceTest.java:248.

### Signatures / Structures

Conserver assertProblemContract(JsonNode schema, String resource). Lire components.schemas.InputProblem et FieldError dans le schéma OpenAPI compilé.

### Tests à implémenter

Vérifier exactement cinq propriétés déclarées et quatre obligatoires. Contrôler le tableau errors facultatif et la référence FieldError avec path et message requis. Conserver les références 400 et les autres statuts POST/PATCH.

Conserver le contrôle exact du JSON historique sans errors et celui des chemins indexés du brouillon. Une cinquième propriété obligatoire, un champ inconnu ou une mauvaise référence doit faire échouer le contrôle.

### Critère de fin - tests verts

Depuis la racine isolée sous JDK 25 avec PostgreSQL jetable et dépendances web installées selon le cycle 001, exécuter `.\gradlew.bat --offline --no-build-cache -x installWeb test --tests '*ActionResourceTest' --tests '*ProjectResourceTest' --tests '*ModelDraftResourceTest'`. Vérifier les XML, les cas négatifs et la réussite des suites ciblées. Partager le résultat, les compteurs et les limites avec qa_regression. Pour la clôture du lot, exiger une finale autorisée `.\gradlew.bat --offline --no-build-cache --rerun-tasks -x installWeb build` verte, sans omission ni assertion affaiblie. Aucune clôture pendant la planification.

### Documentation

Joindre les preuves au reçu de validation et signaler au responsable du guide 039 tout changement visible. Aucun changement de comportement prévu.

### Exemples d'API

Voir task-002-examples.http sur la pile de test isolée uniquement. Comparer le schéma aux corps 400.

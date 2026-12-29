# Tâche #002 - Story #063 : Conserver les échecs entre documents JUnit

## Objectif
Fusionner les cas avant agrégation selon leur identité dans chaque module et suite. Préserver le pire résultat et son diagnostic, signaler le conflit et ne compter le cas qu’une fois.

## Contexte
- NFR: NFR-R-002 NFR-Q-009 NFR-C-008
- [Story 063](../story.md), C3, C5, [fiche B01](../validation/2026-12-27-2149-0178e43/B01.md)
- Constats : B01
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Priorité : P1
- Aligné sur [la conception](../conception.md) et le [protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Sous JDK 25, écrire en anglais code, commentaires, tests et messages de commit. N’effectuer aucun commit ni publication. Préserver les travaux de la tâche 001. Procéder uniquement sur mandat distinct et sous relecture indépendante. Dans build/increment063/duplicates.log, deux documents de même module et suite donnent 1 succès, 0 échec et aucune trace si le succès arrive en premier. En ordre inverse, 1 échec avec ligne 27. Même effet pour deux suites dans un document. Le drapeau incomplete ne restitue pas le diagnostic. La clé de suite déjà vue exclut tous les cas suivants.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/report.py:123–145, ci/test_report.py:50–68 | Modifier si nécessaire | Conserver les échecs entre documents JUnit |

### Signatures / Structures
parse_documents(stage, data, expected) et junit(module, content). Conserver le manifeste #027 et la séparation entre observations et décision de promotion.

### Tests à implémenter
Passer à parse_documents deux suites example de durée 1 sous le module racine avec le même cas passes, une fois vert et une fois en failure AssertionError à la ligne 27. Inverser les entrées, puis les réunir sous testsuites.
Vérifier dans les deux ordres 1 échec, 0 succès, ligne 27 et incomplete vrai. Conserver deux cas distincts et les modules homonymes séparés, sans double comptage des copies identiques.

### Critère de fin - tests verts (obligatoire)
Depuis la racine sous JDK 25, exécuter `python -B -m unittest discover -s ci -t . -p "test*report*.py"`, `node --check ci/runner/collect.cjs` et `python -B tools/workflow.py --story 063`. Avec `$lib` pointant sur le dossier lib de Gradle 9.9.4, exécuter `java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy`. Exiger code 0, aucune omission et conserver les résultats expurgés.
Joindre la preuve du défaut puis du résultat, sans affaiblir ni supprimer de test. Livrer ensemble le changement et ses tests. Renommage en task-002-done.md réservé au coordinateur après validation et revue favorable.

### Documentation
Transmettre à story-docs les limites et le comportement de Build checks pour le guide du workflow en français après validation. Aucun changement de documentation fonctionnelle au stade de l’audit.
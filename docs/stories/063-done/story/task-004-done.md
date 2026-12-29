# Tâche #004 - Story #063 : Donner un diagnostic expurgé par échec Python

## Objectif
Associer à chaque échec un identifiant autorisé, un message et une trace expurgée et bornée. Distinguer les données manquantes. Garder les compteurs et la validation #027 indépendants du détail facultatif.

## Contexte
- NFR: NFR-S-002 NFR-Q-009 NFR-C-007 NFR-C-008
- [Story 063](../story.md), C3, C5, C6, [fiche B03](../validation/2026-12-27-2149-0178e43/B03.md)
- Constats : B03
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1
- Aligné sur [la conception](../conception.md) et le [protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Sous JDK 25, écrire en anglais code, commentaires, tests et messages de commit. N’effectuer aucun commit ni publication. Préserver les travaux de la tâche 001. Procéder uniquement sur mandat distinct et sous relecture indépendante. La projection quick de tools avec un échec et une erreur renvoie un seul diagnostic Python test identifiers unavailable, aucune trace utile et incomplete faux. Le collecteur ne conserve que des compteurs. Le développeur ne peut pas retrouver chaque échec.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/python_checks.py:12–30, ci/isolation.py:197–201, ci/report.py:201–218, ci/test_report.py | Modifier si nécessaire | Donner un diagnostic expurgé par échec Python |

### Signatures / Structures
projection(request, manifest, status, duration_ms, reason, details, observations, image) et python_checks.collect(container, guard, bounded). Conserver le manifeste #027 et la séparation entre observations et décision de promotion.

### Tests à implémenter
Avec ci.test_python_checks.proof(), fixer tools à collected=tests=2, failures=errors=1, exitCode=1. Utiliser la fixture Request de test_identity_profiles_and_unavailable_reports avec quick et details contenant python. Lire suites et incomplete.
Vérifier deux diagnostics distincts, un cas sans détail marqué incomplet et une réussite sans faux échec. Injecter une sentinelle synthétique et du HTML, vérifier leur absence sous forme active et l’invariance du verdict.

### Critère de fin - tests verts (obligatoire)
Depuis la racine sous JDK 25, exécuter `python -B -m unittest discover -s ci -t . -p "test*report*.py"`, `node --check ci/runner/collect.cjs` et `python -B tools/workflow.py --story 063`. Avec `$lib` pointant sur le dossier lib de Gradle 9.9.4, exécuter `java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy`. Exiger code 0, aucune omission et conserver les résultats expurgés. Ajouter `python -B -m unittest ci.test_python_checks`.
Joindre la preuve du défaut puis du résultat, sans affaiblir ni supprimer de test. Livrer ensemble le changement et ses tests. Renommage en task-004-done.md réservé au coordinateur après validation et revue favorable.

### Documentation
Transmettre à story-docs les limites et le comportement de Build checks pour le guide du workflow en français après validation. Aucun changement de documentation fonctionnelle au stade de l’audit.
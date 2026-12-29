# Tâche #005 - Story #063 : Qualifier le parcours Jenkins sur le candidat figé

## Objectif
Compléter seulement les scénarios automatisés manquants de navigation, axe et séparation des droits. Rattacher les preuves des suites et diagnostics à la même révision. Garder les services personnels hors cible.

## Contexte
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- [Story 063](../story.md), C1 à C6, [fiche V01](../validation/2026-12-27-2149-0178e43/V01.md)
- Constats : V01
- Dépend de : Tâche #002, Tâche #003, Tâche #004
- Responsable : story_realisation
- Relecteur : qa_accessibilite
- Priorité : P1
- Aligné sur [la conception](../conception.md) et le [protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Sous JDK 25, écrire en anglais code, commentaires, tests et messages de commit. N’effectuer aucun commit ni publication. Préserver les travaux de la tâche 001. Procéder uniquement sur mandat distinct et sous relecture indépendante. Les assertions HTTP et le modèle Groovy ne prouvent ni le parcours Playwright, ni le focus, ni les droits de deux lecteurs distincts. Aucune suite complète réservée après avis défavorable. Aucune preuve du candidat figé.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/test_build.py:391–451 et 471–547, ci/test_cluster.py:276–283, ci/jenkins/reports.groovy:133–274 | Compléter les tests uniquement | Qualifier le parcours Jenkins sur le candidat figé |

### Signatures / Structures
BuildTests.test_build_checks_history, BuildTests.test_cancelled_between_stages, ClusterTests.test_real_cluster et CheckAction.doIndex. Conserver le manifeste #027 et la séparation entre observations et décision de promotion.

### Tests à implémenter
Après revue favorable et réservation par le coordinateur, utiliser une pile Jenkins jetable du projet et deux périmètres synthétiques. Depuis l’historique ouvrir Build checks, un diagnostic puis revenir au build.
Mesurer à 320 et 1280 px au clavier et au pointeur. Vérifier focus, noms, erreurs, contraste minimal 4,5:1 et zéro nouvelle violation axe. Tester deux builds, relance, profil et branche différents, interruption, métadonnées, refus directs, secrets, expiration, nettoyage et verdict #027 inchangé.

### Critère de fin - tests verts (obligatoire)
Depuis la racine sous JDK 25, exécuter `python -B -m unittest discover -s ci -t . -p "test*report*.py"`, `node --check ci/runner/collect.cjs` et `python -B tools/workflow.py --story 063`. Avec `$lib` pointant sur le dossier lib de Gradle 9.9.4, exécuter `java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy`. Exiger code 0, aucune omission et conserver les résultats expurgés. Après réservation isolée et vérification des images et réseaux par le coordinateur, exécuter `python -B -m unittest ci.test_cluster.ClusterTests.test_real_cluster ci.test_build.BuildTests.test_cancelled_between_stages ci.test_build.BuildTests.test_build_checks_history`. Joindre les rapports Playwright, axe, diagnostics errors-v1 et les inventaires avant/après. Aucun lancement sur une cible personnelle.
Joindre la preuve du défaut puis du résultat, sans affaiblir ni supprimer de test. Livrer ensemble le changement et ses tests. Renommage en task-005-done.md réservé au coordinateur après validation et revue favorable.

### Documentation
Transmettre à story-docs les limites et le comportement de Build checks pour le guide du workflow en français après validation. Aucun changement de documentation fonctionnelle au stade de l’audit.
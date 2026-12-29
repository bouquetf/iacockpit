# Tâche #005 - Story #058 — Rendre les tests de préparation compatibles avec le contrôle Python de la CI

## Objectif
Exécuter tous les cas de portabilité sans omission en conservant les garanties Windows et POSIX de la tâche 001.

## Contexte
- NFR: NFR-C-007 NFR-Q-009 NFR-W-007
- [Story 058](../story.md), C1, [fiche B04](../validation/2026-12-27-1417-0745fbc/B04.md), [contrat CI](../../../../ci/README.md) lignes 115–117.
- Constats : B04
- Dépend de : Tâche #001
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_regression

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. JDK 25. Reproduire le refus décrit dans B04 avant changement. Préserver les données de travail, les contrôles natifs et toutes les assertions. Ne pas assouplir la CI, masquer un test, conditionner sa découverte ni accepter une branche sans assertion. Aucun changement de hook, moteur ou service partagé.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| tools/test_workspace_check.py | Modifier | Rendre PortabilityTest exécutable sans omission sur les deux plateformes |

### Signatures / Structures
Conserver les contrats checked_setting(name) et gradle25() de tools/workspace_check.py. Utiliser des données temporaires. Sur le système opposé, exercer le comportement correspondant avec une entrée portable ou un double ciblé de l’interface système. Conserver la jonction Windows réelle sur Windows et le wrapper 0644 réel sur POSIX.

### Tests à implémenter
Sous Windows et Linux, vérifier le refus d’un parent lié avant tout appel Git et l’acceptation d’un fichier ordinaire. Vérifier le lancement du wrapper sans rendre son fichier exécutable, les arguments hors ligne et le blocage sur version incorrecte. Relever les compteurs avant et après. Vérifier avec la sonde de B04 que complete accepte le témoin et refuse toujours une omission.

### Critère de fin - tests verts
Depuis la racine sur chaque plateforme, Python 3.13.7 et Git compatible, exiger un code 0 et zéro omission pour les suites. Vérifier que tout test collecté a été exécuté et comparer les scénarios avec ceux de 001.

- `python -B -m unittest discover -s tools -p test_workspace_check.py -v`
- `python -B -m unittest ci.test_python_checks`
- `python -B tools/workflow.py --story 058`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Relecture indépendante et renommage par le coordinateur après validation uniquement. Aucune publication.

### Documentation
Consigner dans le reçu les plateformes, les cas natifs et simulés, les compteurs et les limites. Aucun changement d’API ou de guide utilisateur.
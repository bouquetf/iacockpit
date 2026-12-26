# Tâche #001 — Story #066 — Planifier les contrôles du cycle local

## Objectif
Livrer ensemble le contrat CLI et ses consommateurs C1 à C6 de la [story](../story.md).

## Contexte
- Constats : B01
- Priorité : P0
- [Fiche B01](../validation/2026-12-25-2321-edca17d/B01.md) C3/N1. Reprise épuisée, mandat distinct requis. Nécessaire pour la tâche #002.
- Les livrables existent déjà. Limiter la reprise à B01 dans tools/validation_reservations.py, tools/test_validation_plan.py et le guide. Avant correction, reproduire avec candidate(), plan et coordinate(path, plan, operation, expected) les retours A → B → A après un premier start de A, avec retrait du budget puis changement applicatif, et sans suspension avec changement de command. Tester aussi plusieurs remplacements. Conserver l’obligation d’arrêt de A sous verrou avec écriture atomique. Refuser reserve avant confirmation et toute révision périmée sans mutation. Après arrêt vérifié par le coordinateur, exiger un seul start via retry-after-stop puis join des demandeurs concurrents à la nouvelle révision. Préserver suspension simple et remplacement tardif. Simuler sans finale réelle, consigner transitions, révisions, résultats et limites pour la relecture puis la comparaison JetBrains de la tâche #002.
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- [Conception](../conception.md), [contrôles](../qualite.md), [seuils](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md, JDK 25, code, tests et commentaires en anglais. Développer une CLI locale à entrées explicites pour le coordinateur. Préserver les contrôles et les règles de reprise existantes. Aucun service externe, aucune modification des autres stories, aucune publication.

### Fichiers concernés
Créer tools/validation_plan.py, tools/test_validation_plan.py et si utile tools/validation_reservations.py. Créer docs/guides/validation-locale.md. Relier la commande à .agents/skills/story-quality-fr/SKILL.md, .agents/skills/story-task-fr/SKILL.md et .agents/skills/story-loop-fr/references/reprise.md. Aucun autre chemin produit.

### Signatures / Structures
JSON version 1 validé. Séparer décision et réservation atomique par candidat avec révision attendue, refuser les requêtes obsolètes. Réutiliser la vérification stricte de #057. Distinguer travail disponible et blocage externe, sorties expurgées. Aucun verdict ou exécution de commande arbitraire.

### Tests à implémenter
Tous les cas C1–C6 et N1–N3, dont changement de suivi seul, nouvelle série, demandes simultanées et ancienne demande tardive. Comparer trois fois le même scénario en distinguant appels simulés et temps observé.

### Critère de fin - tests verts
Auteur ciblé puis coordinateur pour les suites générales. Codes 0 requis sans désactivation.
- `python -B -m unittest discover -s tools -p test_validation_plan.py`
- `python -B tools/workflow.py --story 066`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`
- `python -B -m unittest discover -s .agents/skills/story-docs/scripts`
- `git diff --check`

### Documentation
Exemple exécutable et limites des preuves, mesures et usages. Le coordinateur seul renomme après contrôle indépendant.

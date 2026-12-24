# Tâche #001 — Story #057 — Mesurer un rejeu complet avant activation

## Objectif
Livrer C1 de la [story](../story.md) avec preuve reproductible.

## Contexte
- Dépend de : Aucune
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_regression
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Créer un scénario reproductible de validation locale avec un défaut puis une correction. Mesurer séparément chaque phase avant activation et conserver cette référence hors Git. Identifier la source de chaque mesure et les données indisponibles. Ne pas solliciter le cluster Jenkins existant.

### Fichiers concernés
tools/validation_metrics.py et tools/test_validation_metrics.py. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Enregistrement JSON v1 par phase, durée monotone, appels, tokens facultatifs, contrôles relancés ou réutilisés et identifiant de scénario.

### Tests à implémenter
Injecter une horloge contrôlée. Distinguer zéro token et compteur absent. Vérifier les durées, le nombre réel d’appels, la restitution après échec et l’absence de chemins privés.

### Critère de fin — tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-001-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

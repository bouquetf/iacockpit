# Tâche #003 — Story #057 — Transmettre un résumé et reprendre une seule fois

## Objectif
Livrer C1 à C4 de la [story](../story.md) avec preuve reproductible.

## Contexte
- Dépend de : Tâche #002
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_trace
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Brancher les mesures et la recherche de preuves aux contrôles de validation. Sur attente inchangée, ne lancer aucune nouvelle mission. Rejouer le scénario initial et publier le comparatif par phase. Vérifier la couverture complète sur candidat isolé en coordination avec la CI.

### Fichiers concernés
tools/validation_summary.py, tools/test_validation_summary.py, règles de story-quality-fr et validation-workflow-fr, docs/guides/workflow.md. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Synthèse JSON v1 selon la conception. État de reprise persistant borné par la preuve et la révision. Rapports détaillés externes référencés.

### Tests à implémenter
Deux attentes puis arrivée de preuve, interruption et rejeu. Exiger une reprise, au moins un appel économisé sur rejeu identique, zéro divergence par rapport au contrôle complet et zéro secret. Tester le refus de livraison incomplète.

### Critère de fin — tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-003-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

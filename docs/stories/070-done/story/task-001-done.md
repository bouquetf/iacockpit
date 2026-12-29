# Tâche #001 - Story #070 - Synchroniser les références autorisées dans le clone isolé

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-C-006 NFR-C-007 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, déploiement personnel ou renommage de tâche. Préserver le travail des autres intervenants.

C2 et C3. Ajouter une source hôte configurable et bornée. Récupérer périodiquement les seules branches explicitement autorisées et master, conserver leurs vrais noms, vérifier les annonces et les objets, publier atomiquement les références du clone isolé. Ne jamais utiliser un remote du candidat comme autorité. Préserver le mode local sans synchronisation des archives et fixtures. Préparer une interface simple à appeler avant le scan en tâche 002. Aucun POST Jenkins dans cette tâche.

Fichiers concernés uniquement pour ce périmètre — ci/sync.py, ci/test_sync.py, ci/source.py.

## Critère de fin - tests verts
Dépôt Git synthétique local, deux branches avec slash et master. Vérifier répétition, déplacement de cible, suppression ou indisponibilité, mauvaise origine, SHA incohérent et refus sans mutation partielle. Aucun tag, aucun secret ni configuration hôte exposés.

Exécuter pour ce périmètre `python -B -m unittest ci.test_sync ci.test_ci` et `python -B tools/workflow.py --story 070`. Exiger code zéro sans masquer d’échec. Consigner commandes, résultats, limites et comportement à transmettre à story-docs. Le coordinateur ferme la tâche après relecture.

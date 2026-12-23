# Tâche #008 - Story #025 — Installer le cluster Jenkins indépendant

## Objectif
Créer ci/compose.yaml et une configuration déclarative de confiance, images et plugins verrouillés, Jenkins LTS persistant zéro exécuteur, deux agents WebSocket mono-exécuteurs et réseaux privés séparés. Interface sur 127.0.0.1 uniquement. Authentification obligatoire, identifiants générés hors dépôt. Jobs Pipeline versionnés par branche, séparés de la configuration candidate, avec délai et sérialisation. Documenter le contrat pour l’adaptateur.

## Contexte
- [Story](../story.md)
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_architecture
- Dépend de : Aucune

## Prompt
Lire [ADR 002](../../../architecture/adr-002-jenkins-local.md), [conception](../conception.md), [qualité](../qualite.md) et [CI-1](../non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. Code, tests, commentaires et commits en anglais. Aucun commit ni renommage par l’auteur. Ne jamais utiliser un environnement personnel.

### Fichiers concernés
ci/compose.yaml, ci/jenkins/, ci/test_cluster.py, ci/.gitignore, ci/README.md

### Signatures / Structures
Contrat v1, dépôt logique, ref complète, SHA immuable, tentative, parent éventuel. Le pipeline reçoit les métadonnées validées. Préserver la traçabilité du prototype. Les scénarios des anciennes fiches s’appliquent aux composants de remplacement.

### Tests à implémenter
Vérifier le graphe réel et négatif (partage, socket, ports), recréer et tester un job réel sur cluster jetable.

### Critère de fin - tests verts
À la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, puis docker compose -f ci/compose.yaml config -q et python -m unittest ci.test_cluster -v. Codes 0 et aucune régression. Isoler les ressources par projet Compose et nettoyer uniquement celles du test. Fournir preuves et limites au relecteur. Clôture par le parent après contrôles.

### Documentation
Expliquer les effets et limites en français dans le guide technique si le périmètre le permet et les transmettre à story-docs. Aucun changement de documentation fonctionnelle avant GO.

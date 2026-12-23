Copie de lecture du prompt 010. Le transfert PowerShell a remplacé les accents par des points d’interrogation dans le prompt figé. La dépendance 009, déjà terminée avant le cycle, a été vérifiée manuellement. Le plan et son empreinte restent inchangés.

# Tâche #010 - Story #025 - Résoudre les diagnostics Python avant inspection finale

## Objectif
Lever le prérequis technique de la tâche 005 sans changer le contrat Jenkins ni désactiver de contrôles.

## Contexte
- [Story #025](../../story.md), C1 à C5, [Q01](../../validation/20261222-2133-8661456/Q01.md), conception, qualité et CI-1 inchangés.
- Priorité : P0
- Responsable : story_realisation
- Relecteur : qa_statique
- Dépend de : Tâche #009
- Nécessaire pour : Tâche #005

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et commits en anglais. Reproduire sur la copie inspectée les diagnostics de build/validation/jenkins-live-inspect/rapport.md. Corriger au plus près des usages. Préserver la portée et les assertions des tests, les refus et les codes de retour. Aucun masquage ni changement de profil. Ne jamais viser le cluster permanent.

### Fichiers concernés
ci/test_ci.py, ci/client.py, ci/measure.py, ci/__main__.py et ci/jenkins/credentials.py uniquement.

### Signatures / Structures
Garder les commandes, les requêtes Jenkins et les formats échangés. Vérifier les types et les cas absents.

### Tests à implémenter
Préserver les scénarios existants et couvrir les branches nouvelles si nécessaire.

### Critère de fin - tests verts
Sous Python 3.13, python -m compileall -q ci et python -m unittest discover -s ci -v, codes 0, aucun saut. Nouvelle inspection Project Default sans diagnostic sur ces fichiers et revue indépendante.

### Documentation
Signaler les limites au coordinateur, sans publication fonctionnelle.

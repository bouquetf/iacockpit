# Tâche #003 - Story #066 - Corriger les deux diagnostics Python

## Objectif
Lever les deux alertes faibles nouvelles de la comparaison JetBrains complémentaire après I01. Préserver C3 et N1 de la [story](../story.md).

## Contexte
- Dépend de : Tâche #001
- Priorité : P0
- Responsable : story_realisation
- Relecteur : story_relecture
- Preuves avant intervention dans build/066-ide/review/collecte.md. [Conception](../conception.md) et [protocole](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Conserver Java 25. Limiter la reprise à PyInconsistentReturnsInspection dans coordinate et PyPep8NamingInspection sur ReservationTest.setUp. Aucun changement de profil, seuil, suppression de diagnostic ou API publique. Préserver les mandats des autres travaux.

### Fichiers concernés
tools/validation_reservations.py et tools/test_validation_plan.py uniquement.

### Signatures / Structures
Rendre explicite le résultat de coordinate hors du contexte de verrouillage. Préserver la section critique, les erreurs, la migration v1 et les transitions v2. Utiliser une préparation de test reconnue par unittest qui garantit une ressource temporaire par test et son nettoyage même en échec.

### Tests à implémenter
Préserver toutes les assertions et vérifier la préparation indépendante, les réservations concurrentes, arrêts, retours A → B → A et refus des états périmés. Vérifier les deux diagnostics dans la tâche 002.

### Critère de fin - tests verts
Auteur ciblé puis coordinateur pour les contrôles généraux. Codes 0 requis.
- `python -B -m unittest discover -s tools -p test_validation_plan.py`
- `python -B tools/workflow.py --story 066`
- `python -B -m unittest discover -s tools`
- `git diff --check`

### Documentation
Restituer limites et impacts au coordinateur. Aucune modification du guide si le contrat reste inchangé. Aucun commit ni publication.

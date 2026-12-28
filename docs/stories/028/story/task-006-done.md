# Tâche #006 - Story #028 - Raccorder le reçu de confiance à TEST

## Objectif
Lever le défaut de raccordement de [B03](../validation/2026-12-27-1418-0745fbc/B03.md) avant la qualification 005.

## Contexte
- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-R-002 NFR-R-003 NFR-S-006
- Dépend de : Tâche #003, Tâche #004
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_securite

## Prompt
Sur mandat explicite, lire AGENTS.md et CONTRIBUTING.md. JDK 25, anglais pour le code, les tests et les commentaires. Conserver les protections de #027. Traiter le dépôt explicite du condensat approuvé par le responsable indépendant sur l’hôte privé. Corréler la tentative, le manifeste et le paquet à la décision vérifiée. Aucune approbation automatique du candidat. Isoler les refus, les rejeux et les courses, protéger les diagnostics. Aucun commit ni publication.

### Fichiers concernés
ci/service.py, ci/deployment.py, ci/evidence.py, ci/test_deployment.py, ci/test_broker.py et ci/README.md uniquement.

### Signatures / Structures
Intégrer avec scan, promotion.decision et enqueue_pass. Conserver la commande manuelle. Activer uniquement dans une installation TEST dédiée.

### Tests à implémenter
Succès vérifié, altération, absence, conflits, rejeu concurrent et reprise. Aucun changement sur simple SUCCESS ou échec de revue.

### Critère de fin - tests verts
python -B -m unittest ci.test_deployment ci.test_broker ci.test_deployment_runtime et python -B tools/workflow.py --story 028. Relecture indépendante puis qualification réelle avec 005.

### Documentation
Documenter l’installation de confiance et ses limites dans le guide technique.

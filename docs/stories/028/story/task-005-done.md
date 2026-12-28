# Tâche #005 - Story #028 - Prouver le déclenchement automatique depuis Jenkins

## Objectif

Une seule bascule automatique vers le paquet exact sans compilation supplémentaire. Aucune bascule sur succès incomplet, reçu altéré ou obsolète. Rapports relisibles après arrêt et aucune ressource résiduelle.

## Contexte

- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-R-002 NFR-R-003 NFR-S-006
- [Story 028](../story.md), C2 C3 C6 C7 C8, [conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md)
- [Fiche B03](../validation/2026-12-27-1333-7fba426/B03.md)
- Constats : B03
- Dépend de : Tâche #003, Tâche #004
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_robustesse

La sonde verte utilise une réponse Jenkins simulée, appelle directement enqueue_pass et process et arrête un contrôleur sans réseau qui n’a pas produit le paquet. Le watcher vide la file. Seule la commande de promotion la remplit après décision. La liaison automatique du succès complet au service réel reste sans preuve, tout comme les pics de concurrence sur cette révision.

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, Python 3.13, code, tests, commentaires et messages de commit en anglais. Aucun commit ni publication. Cette fiche ne lance aucune reprise de la tâche 002. N’agir que sur mandat ultérieur et après vérification de la révision. Commencer par collecter la preuve sur une pile de confiance jetable autorisée. Étendre uniquement la sonde si nécessaire. Mesurer les intervalles (une exécution par branche, deux au total), vérifier le rejeu, la survie à l’arrêt de son seul contrôleur et les inventaires. Ne pas fabriquer une approbation. Si le raccordement manque, documenter le défaut pour décision distincte.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/probe_deployment.py | Vérifier | Compléter la preuve de déclenchement si nécessaire sur une pile jetable |
| ci/test_build.py, ci/service.py, ci/evidence.py | Lire | Suivre le passage des contrôles à la demande TEST |

### Signatures / Structures

deployment.enqueue_pass(registry, row, details), service.scan(registry, runtime=None), DeploymentProbe.queue(self). Points d’entrée dans ci/evidence.py:693–700, ci/service.py:29–56, ci/probe_deployment.py:73–85 et 115–164, ci/test_broker.py:2091–2098.

### Tests à implémenter

Sur deux branches synthétiques distinctes, rapprocher numéro Jenkins, approbation indépendante #027, SHA, parents, manifeste, paquet archivé et instance. Observer la bascule au cycle suivant sans intervention après PASS. Comparer à un reçu manquant et à un succès tardif. Comparer avant et après sur données synthétiques sans accès au Jenkins existant. Refuser aussi le paquet altéré. Conserver des preuves expurgées même en cas d’échec. Ne pas traiter les reçus simulés comme des preuves Jenkins.

### Critère de fin - tests verts

1. Depuis la racine, `python -B -m unittest ci.test_build.BuildTests.test_targeted_builds_after_observer_restart`, `python -B tools/workflow.py --story 028`. Exiger aussi les intervalles réels et la preuve de la bascule. Le test de redémarrage seul ne suffit pas.
2. Uniquement sur pile jetable autorisée après contrôle des prérequis de ci/README.md (images locales, plages libres, configuration synthétique, Chromium verrouillé), `.\gradlew.bat quarkusBuild` et `python -B -m ci.probe_deployment`. Deux instances distinctes, refus sans perte, aucun résidu.
3. Codes zéro, aucun test supprimé ou ignoré, aucun nouveau diagnostic d’erreur. Une seule bascule automatique vers le paquet exact sans compilation supplémentaire. Aucune bascule sur succès incomplet, reçu altéré ou obsolète. Rapports relisibles après arrêt et aucune ressource résiduelle.
4. Remettre les preuves à qa_robustesse. Renommage en task-005-done.md réservé au coordinateur après validation indépendante.

### Documentation

Transmettre à story-docs le résultat observable et les limites de confidentialité ou de qualification pour le guide TEST en français. Aucune nouvelle API.

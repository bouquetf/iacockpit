# Tâche #001 - Story #028 - Déployer depuis une décision complète

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Priorité : P1
- NFR: NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

C3 C6 C7 C8. Créer le mécanisme hôte avec interface de runtime injectable. Déclencher automatiquement sur PASS de la promotion explicite #027 après Jenkins. Ne jamais dériver une approbation depuis le candidat. Journal local durable et idempotent, recontrôle sous verrou, reprise sur échec. Tests déterministes avec runtime simulé. Préserver la commande existante sans démarrage non configuré. Refuser tout manifeste altéré, même si Jenkins annonce le succès.

Fichiers concernés uniquement pour ce périmètre — ci/deployment.py, ci/test_deployment.py, ci/evidence.py, ci/service.py, ci/__main__.py, ci/test_broker.py.

## Critère de fin - tests verts
Deux branches avec sentinelles différentes, succès rejoué, échec de santé, version ou fumée, paquet incomplet et ancien résultat tardif. Comparer les empreintes et inspecter ports, réseaux et volumes. Vérifier la survie à l’arrêt du seul Jenkins jetable.

Exécuter pour la partie attribuée `python -B -m unittest ci.test_deployment ci.test_broker` et `python -B tools/workflow.py --story 028`. Exiger code zéro sans test désactivé. Les scénarios réels de déploiement relèvent de la seconde tâche de #028. Documenter preuves, limites et résultat utilisateur pour story-docs. Renommage par le coordinateur après revue.

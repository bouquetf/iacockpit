# Tâche #002 - Story #028 - Isoler le runtime et publier les liens TEST

## Contexte
- Dépend de : Tâche #001
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

C1–C8. Brancher le runtime Docker dédié, les sondes et la page de suivi sur la décision. Étiqueter le paquet à exécution, garder les rapports. Couvrir les scénarios réels et documenter le lancement isolé. Refuser tout manifeste altéré, même si Jenkins annonce le succès.

Fichiers concernés uniquement pour ce périmètre — ci, src/main, src/test, web/src, web/tests.

## Critère de fin - tests verts
Deux branches avec sentinelles différentes, succès rejoué, échec de santé, version ou fumée, paquet incomplet et ancien résultat tardif. Comparer les empreintes et inspecter ports, réseaux et volumes. Vérifier la survie à l’arrêt du seul Jenkins jetable.

Exécuter pour la partie attribuée `python -B -m unittest ci.test_deployment ci.test_broker` et `python -B tools/workflow.py --story 028`. Exiger code zéro sans test désactivé. Les scénarios réels de déploiement relèvent de la seconde tâche de #028. Documenter preuves, limites et résultat utilisateur pour story-docs. Renommage par le coordinateur après revue.

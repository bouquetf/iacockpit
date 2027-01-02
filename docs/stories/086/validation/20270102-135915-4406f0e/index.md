# Story 086 · GO avec réserves

Audit local du 2 janvier 2027 sur `story/086-automatic-attestation`, base et HEAD `4406f0edffcdc851df7b02df3bf63981b093ad1e`. Cycle 001, tentative 1, politique errors-v1. Périmètre initial de l’audit de neuf fichiers suivis et dix nouveaux. Le coordinateur a précisé ensuite les commandes de test de l’hôte et la conservation du rapport dans les guides. Les quatre objets Python restent ceux du [reçu de tâche](../../cycles/001/task-001.md).

| Critère | Vérification locale |
| --- | --- |
| C1 | Commandes de planification, revue et livraison, statut sans émission et soumission automatique du coordinateur après succès. Aucun déclencheur autonome installé sur l’hôte. |
| C2 | Comparaison des liaisons et du contexte réel. Après perte du retour, même ressource. Refus des dérives au PUT et au GET, révocation et expiration. La fraîcheur vaut au contrôle avant conservation du rapport. |
| C3 | Registre existant en lecture seule. Pas de mise en file TEST ni d’approbation. Vérification du JSON privé et du refus de remplacement. |
| C4 | Sorties expurgées et causes distinctes, procédure de reprise et circuit d’exception. Les décisions antérieures restent attachées à leur tentative. |

## Contrôles sur la version corrigée

Outre les 17 tests et deux migrations du reçu, 53 contrôles en 62,774 s, 18 en 0,629 s et huit du registre de missions en 0,118 s, tous réussis (code 0). Commandes depuis la racine du worktree sous Windows avec Python 3.13.7 et Git, dépôts temporaires autorisés. Le mode discovery résout les imports propres à tools. Une première invocation du registre comme module ne trouvait pas workflow. La suite du client est une commande de l’hôte, hors des deux suites Python rapides de Jenkins.

```text
python -B -m unittest ci.test_broker.PromotionTests ci.test_broker.AdmissionTests ci.test_observations tools.test_delivery_scope
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B -m unittest discover -s tools -p test_workflow.py
python -B tools/workflow.py --story 086 --missions docs/stories/086/cycles/001/missions.json
```

[Quatorze exigences](../../non-fonctionnel.md) rattachées. Compilation en mémoire et contrôle Git des espaces sans erreur. Aucune modification du client web, du serveur Java ou du schéma produit. UI, navigation, Gradle et images applicatives hors périmètre de cet audit ciblé. Inspection JetBrains facultative non confirmée. Aucune conclusion sur la qualification Jenkins ou le déploiement.

## Relectures et limites

- t861, vers 13 h 59, environ deux minutes. Traçabilité locale vérifiée sur les quatre objets et les assertions C1 à C4. Les suites additionnelles sont consignées ci-dessus.
- g861, vers 13 h 59, environ une minute. Registre, rôles distincts et périmètre vérifiés. Écart de rotation documenté, le même auteur a effectué la reprise. La relecture est indépendante. Aucune revendication de conformité intégrale. Isolation effective et coûts non mesurés.
- v861, à partir de 13 h 59, validation indépendante et synthèse des axes métier, conception, robustesse, régression, sécurité, exécution, diagnostics et couverture dans un seul contexte pendant environ trois minutes. GO avec réserves. Un arrêt brutal pendant la publication du rapport peut laisser deux noms. Le client refuse la reprise tant que le lien supplémentaire persiste. La [procédure](../../../../guides/attestation-automatique.md) précise la réconciliation privée.

SOLID et DRY, le transport est isolé et réutilise la décision de promotion existante. KISS et YAGNI, une opération explicite de lecture et une demande idempotente, sans nouveau démon ni droit de publication. L’unicité persistante, la correspondance PR et pointes et l’habilitation restent sous la responsabilité du service indépendant. Le précontrôle de l’hôte est bloqué. La livraison exige le service qualifié et de nouvelles preuves sur le candidat exact.

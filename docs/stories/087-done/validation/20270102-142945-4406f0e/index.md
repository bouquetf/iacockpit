# Story 087 · GO avec réserves

Audit du 2 janvier 2027 sur la branche story/087-reusable-issuer, base et HEAD 4406f0edffcdc851df7b02df3bf63981b093ad1e. Premier cycle, politique errors-v1. Périmètre Python, guides et orchestration. Les cinq objets et les empreintes des prompts figurent dans les reçus de [préparation](../../cycles/001/task-001.md) et de [service](../../cycles/001/task-002.md). Voir les [quatorze exigences](../../non-fonctionnel.md).

| Critère | Résultat sur banc local |
| --- | --- |
| C1 | Publication exclusive, relance et démarrages simultanés réussis. Une autorité étrangère et une expiration simulée avec la vérification OpenSSL à 370 jours ont été refusées. Identité technique créée et revalidée sur le poste, sans habilitation. |
| C2 | Processus locaux de test avec configuration isolée, réemploi du premier serveur, arrêt propre au renouvellement puis à la révocation. Correction du changement de configuration revérifiée par le test ciblé. |
| C3 | Le serveur et le client de la PR #106, version 15a685fd232dd0f823833c0b7f542e4be8a9eb19, ont communiqué par mTLS sur un port éphémère. Attente (2), deux succès (0) séparés par un redémarrage, révocation (2), nouveau redémarrage et ancien résultat favorable refusé (2). Profil temporaire, Jenkins et autorité synthétiques. Le contrôle de promotion utilise les originaux du jeu de test. |
| C4 | Délais de vérification étendus côté client, sonde de disponibilité conservée à cinq secondes. PUT et GET ont réussi avec vérification ralentie à 5,71 et 5,70 secondes. La sortie ne divulgue pas de condensat privé. La procédure explique les refus, la reprise, la distinction entre identité et droit d’émettre. |

## Exécution

Sous Windows, Python 3.13.7 et OpenSSL de Git, neuf tests d’identité et seize du service réussis. En complément, 29 tests en 39,245 s et huit en 0,058 s, codes 0 sur la base de cette branche. Les modules de promotion, observations, classement et workflow n’ont pas changé depuis ces exécutions. Commandes utilisées depuis le worktree, avec répertoires temporaires autorisés.

```text
python -B -m unittest -v ci.test_issuer_identity
python -B -m unittest -v ci.test_issuer
python -B -m unittest ci.test_broker.PromotionTests ci.test_observations tools.test_delivery_scope
python -B -m unittest discover -s tools -p test_workflow.py
python -B tools/workflow.py --story 087 --missions docs/stories/087/cycles/001/missions.json
```

Le coordinateur a exécuté des sondes complémentaires hors suite, dont le parcours interbranches après correction des délais sur le client. Sur cette branche cliente, 16 tests réussis, dont le test de délai initialement en échec. Les appels au vérificateur ont été ralentis sur le banc. Cette mesure ne prédit pas le coût d’une qualification réelle. Une sonde de disponibilité peut expirer lorsque le serveur traite déjà une demande longue. Reprendre après son terme.

## Contrôles indépendants

- v87, vers 14 h 29, environ deux minutes. GO local avec réserves, axes métier, architecture, régression, sécurité, robustesse, exécution, diagnostics et synthèse regroupés dans un contexte indépendant. Guide, AGENTS et consignes de planification et livraison de 14 h 28 relus. Compilation en mémoire sans avertissement.
- g87, vers 14 h 30, environ une minute. Rôles, périmètres et budgets vérifiés. r872 a confirmé explicitement les trois objets finaux 8a920f6, 744ca7b et 23ebc91 du reçu 002. Les dernières corrections sont intervenues pendant la rédaction.
- t87, vers 14 h 30, environ une minute. Rapprochement des deux prompts et des cinq objets avec les reçus. Les commandes et la révision cliente demandées sont consignées ci-dessus.

SOLID et DRY, séparation entre identité, politique et transport, réemploi de la décision de promotion. Un contrôle des permissions Windows est partiellement dupliqué. KISS et YAGNI, registre local unique pour les liaisons et décisions, aucune installation système automatique. Aucun impact applicatif Java, web ou UI dans ce diff. Inspection IDE facultative non effectuée.

## Limites de la livraison

Le banc remplace les permissions positives de l’administration indépendante et les données Jenkins. Le refus des permissions inadéquates a été testé sous Windows. Linux, un arrêt brutal pendant la génération et le fonctionnement avec une autorité de production restent à qualifier. Le diagnostic général hors mandat absent manque de précision. Le plan local ne confirme aucune qualification externe. L’hôte ne dispose pas du mandat. Ce verdict ne permet ni émission réelle, ni qualification par le candidat lui-même, ni fusion.

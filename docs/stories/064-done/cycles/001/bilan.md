# Story 064 · Cycle 001 · NO GO

Tentative 1 sur 2, le 30 décembre 2026 de 00 h 09 à 00 h 46 environ. Une reprise ciblée. Premier audit sans précédent. Le [résultat](resultat.json) recommande CONTINUER et exige une décision humaine. Le seul cycle autorisé est terminé. Aucun motif de récurrence, d’épuisement du délai ou de blocage externe.

La restauration sur une cible neuve fonctionne dans le scénario testé. Quatre défauts relevés par inspection empêchent de garantir la couverture des données avant mise à jour et le nettoyage après interruption. Aucune perte réelle observée.

## Valeur et réalisation

La seule [tâche prévue](plan.json), [001](../../story/task-001-done.md), est terminée. Les commandes backup et restore vérifient PostgreSQL et les fichiers du catalogue sur une cible isolée. La référence privée vers la dernière sauvegarde vérifiée est remplacée atomiquement. La mise à jour attend une preuve courante sur les installations reconnues. Orchestration, stockage et opérations PostgreSQL sont séparés. La reprise a corrigé la confusion entre racine de volume et sous-répertoire installé, avec reproduction en échec puis test réussi.

## Vérifications et limites

Sur story/064, base a9f96ce, le [reçu](task-001.md) et le [suivi](suivi.md) confirment un contenu applicatif identique entre les contrôles ciblés b42d8268 et la suite finale d73f0593. Les relecteurs ont réutilisé ces preuves sans répéter la suite.

| Contrôles sur le candidat corrigé | Résultat |
|---|---|
| Récupération et déploiement simulé | 18 tests en 16,803 s et 12 en 0,220 s, tous réussis |
| Suite Python complète sans cache | 203 tests réussis sans omission en 258,735 s, incluant les tests ciblés |
| Recette isolée PostgreSQL 17 | 27,103 s. Écriture concurrente bloquée. A restaurée sans source après interruption de B. Témoin privé inaccessible depuis TEST. Inventaires Docker iac064 vides avant et après |
| Diagnostics errors-v1 | Aucune erreur ni alerte sur 36 fichiers de référence et 41 fichiers candidats |

Le lanceur privé a renvoyé 1 car des sorties suivaient le résumé OK. Le rapport JSON confirme le code 0 de la suite. Lecture corrigée et vérifiée sur le rapport conservé. Aucun dépassement de mandat signalé. Passes secondaires de préparation groupées, auteurs et relecteurs distincts. Horaires arrondis, coût et isolation effective non mesurés.

Les [seuils](non-fonctionnel.md) de confidentialité, concurrence et fidélité sont atteints pour le scénario exécuté. La corrélation des ressources, le diagnostic et le nettoyage après perte de réponse Docker restent insuffisants. Durées exploratoires. Références Git et registre Flyway synthétiques. Aucun démarrage applicatif, déploiement réel, build Java ou contrôle navigateur pour cet outillage Python. Le [guide technique](../../../../guides/deploiement-local.md) décrit la procédure. Guide fonctionnel et changelog différés jusqu’au GO.

## Corrections obligatoires

L’[audit](../../validation/20261230-0043-a9f96ce/index.md) ouvre quatre tâches P1 pour fix_backend, sans dépendance fonctionnelle. Les modifications communes doivent être réalisées successivement. Aucune de ces corrections exécutée ou revérifiée.

| Constat | Tâche | Résultat attendu |
|---|---|---|
| [B01](../../validation/20261230-0043-a9f96ce/B01.md) | [002](../../story/task-002.md) | Refuser avant remplacement toute source ou migration effective non couverte. |
| [B02](../../validation/20261230-0043-a9f96ce/B02.md) | [003](../../story/task-003.md) | Vérifier le volume de catalogue existant avant de dispenser un premier démarrage de sauvegarde. |
| [B03](../../validation/20261230-0043-a9f96ce/B03.md) | [004](../../story/task-004.md) | Identifier la version locale construite par Compose. |
| [B04](../../validation/20261230-0043-a9f96ce/B04.md) | [005](../../story/task-005.md) | Retrouver les ressources créées malgré une réponse perdue, préserver les autres cibles et le diagnostic initial. |

À différer, mesurer le temps de verrouillage et la mémoire sur de gros historiques, documenter la rétention des copies inachevées et remplacer le chemin absolu affiché par le déploiement par un identifiant.

## Décision demandée

Autoriser un cycle 002 sur story/064 à partir de la tâche 002 ou maintenir la pause. Reproduire chaque défaut avant correction, vérifier les refus et le cas nominal, puis reprendre la recette isolée avec inventaires, la suite complète et une validation indépendante. Exiger la levée des quatre P1 sans régression. Aucune livraison autorisée.

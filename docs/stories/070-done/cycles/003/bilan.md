# Story 070 — cycle 003 — GO avec réserves

[Décision](resultat.json) RENDRE_AVEC_RESERVES, tentative 1/2 de la nouvelle série. Du 28 décembre 2026 à 21 h 35 au 29 vers 2 h 36, environ cinq heures selon le [suivi](suivi.md), interruptions incluses. Après le [NO GO précédent](../002/bilan.md), les six critères sont couverts pour Jenkins local sans exposition extérieure. Aucune pause finale ni épuisement du budget. [Audit indépendant](../../validation/2026-12-29-0221-9a7b13e/index.md).

## Résultat pour le contributeur

Les deux jobs distinguent la branche combinée à sa cible et le commit intégré à master. La simulation refuse une preuve de branche pour master et conserve la dernière TEST saine en cas de panne. Le registre local évolue vers v7. Aucun nouveau contrat HTTP.

Les quatre tâches du [plan](plan.json) sont closes.

- [005](task-005.md) résout B08 après reprise. Une cible revenue entre deux observations après relance est réadmise. La promotion exige un nouvel accord.
- [006](task-006.md) est close administrativement. Après suspension du contrôle et décision utilisateur, B09 reste dispensé et non vérifié après modification. Le risque en cas de retrait ou d’expiration pendant l’attente doit être réexaminé avant tout élargissement de l’accès.
- [007](task-007.md) résout B10 à 320 × 800. Après perte de réponse, le focus rejoint l’alerte, la sélection persiste et le nouvel essai produit une seule modification.
- [004](task-004.md) résout B06. Au premier passage, 25/26, le diagnostic omettait la tâche Gradle malgré le refus attendu. La reprise après correction confirme trois intervalles complets.

## Preuves et limites

Branche story/070 à 9a7b13e6 avec modifications locales. Réservation 37, copie isolée 2b2dfa73, empreinte a396897c. Les revues ont réutilisé les résultats Docker en contrôlant 167 entrées applicatives et 29 entrées qualité, traces et diagnostics errors-v1. Aucun écart de mandat établi, isolation effective des contextes non garantie.

| Suite | Résultat |
|---|---|
| Préparation et synchronisation ciblée | 75 réussites puis un contrôle réussi |
| Cluster et construction | 26/26 en 2 730,224 s, hors B09 |
| Qualification | 6/6 en 1 187,518 s, cinq archives vérifiées |
| Web | 98 réussites, composant de 15/16 à 16/16 |
| Chromium isolé | 48/48 après une invocation interrompue sans rapport |
| Paquets de qualification et concurrence | 48 tests réussis et 15 audits axe par paquet |

Un actif par branche, deux au total. Aucun accès croisé échantillonné ni résidu ciblé. Mesures de détection jusqu’à 197 ms sur 60 s visées, cumul maximal de 319,843 s sur 1 800 s. Pic échantillonné de 4,03 CPU pour 4 recommandés. Autres pics inconnus. Surveiller le coût des recherches sur historique volumineux. Les captures détaillées du focus viennent de la suite isolée. Autres largeurs et annonces vocales non établies pour ce scénario. Approbation simulée. Aucun déploiement personnel.

## Choix de livraison

[008](../../story/task-008-done.md), seule tâche ouverte, P3 facultative sans dépendance, revient à story_realisation avec revue qa_regression. Corriger la procédure v7 et ses sauvegardes avant migration, voir [réserves](reserves.md). [Guide fonctionnel](../../../../functional/070.md) et [nouveautés](../../../../../CHANGELOG.md) actualisés et vérifiés.

Préparer la livraison avec réserves, traiter 008 séparément ou suspendre. Avant toute livraison vers master, réconcilier ci/README.md, docs/guides/workflow.md et web/tests/e2e/ui.test.ts avec la cible actualisée. Inclure ci/sync.py, ci/test_sync.py et ci/test_qualification.py et requalifier le candidat. Une PR dédiée et un Jenkins vérifié sur son SHA exact précèdent tout accord de fusion.

# Reprise de la livraison de #036

Le [bilan du cycle 003](bilan.md) et le [dernier audit](../../validation/20261230-0208-a9f96ce/index.md) portent sur le service de préparation et ses tests. Les sessions d’agents restent du ressort de [#037](../../../037/story.md).

Le 2 janvier 2027, la reprise de la [PR #86](https://github.com/bouquetf/iacockpit/pull/86) sur `0b2493b` conserve les deux entrées du journal des changements. La sauvegarde de #064 exigeait sept migrations et refusait le paquet avec le journal des consignes. La reprise adapte la couverture de récupération à cette migration, sans modifier le schéma historique des copies.

Les 70 tests de récupération passent. Sur PostgreSQL 17 isolé, le contrôle a restauré une copie 1.6.0 avant la migration, puis une copie 1.7.0 avec un journal renseigné. La vérification après redémarrage, le refus d’une écriture concurrente et la récupération après interruption ont réussi sur données synthétiques. L’essai utilise les scripts SQL réels et une table d’historique Flyway synthétique.

Les preuves du cycle précédent ne qualifient pas la nouvelle révision. La vérification Jenkins, la collecte propre à cette tentative, la revue indépendante et la décision de fusion restent distinctes. La préparation de cette archive ne débloque pas #037 avant intégration.

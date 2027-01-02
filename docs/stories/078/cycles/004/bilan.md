# Story 078 · GO avec réserves facultatives

La [tâche 004](../../story/task-004-done.md) est terminée. Le [résultat](resultat.json) rend la main sans nouvelle reprise. Une tentative, aucun constat ni travail obligatoire restant dans le cycle.

## Ce qui change

Dans le cadre d’un mandat, le coordinateur peut engager une correction après le premier échec sans redemander l’objectif si le bilan a été transmis et que les contrôles passent. La [revue de la PR #103](https://github.com/bouquetf/iacockpit/pull/103) sur `73deea8` a révélé deux lacunes malgré les tests réussis.

La reprise vérifie maintenant que le plan est toujours celui du bilan. Elle contrôle une nouvelle fois les exemples HTTP, y compris les renommages lors de la clôture. Un plan simplement remis en forme reste valide. Une référence perdue ou altérée empêche la création du plan suivant. Un ancien résultat sans empreinte conserve la voie manuelle.

Le bilan refuse aussi un GO, même avec réserves, après modification de la story ou des consignes d’une tâche initiale encore ouverte. Un NO GO signale la dérive et suspend la suite. Les contrôles reprennent normalement une fois la portée réconciliée.

## Vérifications et suite

L’[audit indépendant](../../validation/20270102-122454-73deea8/index.md) confirme les 13 liens de la [matrice](../../non-fonctionnel.md), les 56 tests dont quatre nouveaux, les six scénarios Git et les trois variations de plan du [reçu](task-004.md). La simulation complémentaire confirme 512 admissions et 2 304 refus. La couverture JetBrains reste inconnue et facultative. Le [suivi](suivi.md) justifie la mise à jour du seul guide de développement.

Publier les deux corrections ensemble sur la PR #103, requalifier le nouveau commit et présenter sa revue. Les preuves de l’ancienne tentative restent historiques. Le reçu indépendant, la décision de fusion, le retrait distant et le déploiement restent distincts.

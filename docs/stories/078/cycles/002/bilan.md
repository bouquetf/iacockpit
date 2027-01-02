# Story 078 · GO avec réserves facultatives

Le cycle 002 rend le résultat après une tentative. La [tâche 002](../../story/task-002-done.md) est terminée. Aucun constat ni travail obligatoire en attente dans le lot.

## Ce qui change

Après une tâche réussie, une nouvelle confirmation n’apporte aucune information si la suite est prévue et la relecture favorable. Après un premier échec corrigeable, transmettre le bilan reste utile. Redemander le même objectif peut être évité une fois quand le mandat et les preuves le permettent. Le suivi pas à pas, la recette obligatoire, les arbitrages et les décisions de livraison gardent leur place.

La revue de la PR #102 a montré qu’un exemple HTTP pouvait changer après ce bilan sans invalider la reprise. Le planificateur compare désormais les noms et empreintes des exemples, y compris ceux des tâches terminées. Il accepte leur clôture normale et les nouvelles tâches issues de l’audit. Un ancien dossier sans ces preuves garde la voie manuelle.

## Vérifications et suite

L’[audit indépendant](../../validation/20270102-111051-f9afd83/index.md) confirme les 13 liens de la [matrice](../../non-fonctionnel.md), les 45 tests ciblés et les deux scénarios Git du [reçu](task-002.md). Les six nouveaux tests sont inclus dans le total. La couverture JetBrains reste inconnue et facultative. Le [suivi](suivi.md) justifie la mise à jour du seul guide de développement.

Publier le correctif sur `story/078-human-decisions` pour la PR #102. La qualification de la nouvelle paire et la lecture indépendante précèdent toute décision de fusion sur master. Aucun accord ni résultat Jenkins de la révision précédente ne se transmet.

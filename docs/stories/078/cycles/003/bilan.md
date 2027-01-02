# Story 078 · GO avec réserves facultatives

La [tâche 003](../../story/task-003-done.md) est terminée et relue. Une tentative, aucun constat ni travail obligatoire en attente dans le lot.

## Résultat pour le responsable de la story

Après un premier échec corrigeable, transmettre le bilan reste utile. Redemander l’objectif déjà confié est superflu quand les tâches sont dans le mandat et les preuves restent valides. Une correction réellement nouvelle peut alors être réalisée et validée une fois sans nouvelle interruption.

La revue de la PR #102 sur `5b399bb` a révélé une limite du contrôle des tâches. Une tâche déjà terminée avant le mandat pouvait être rouverte sous le même numéro et traitée comme une création. L’inventaire contient désormais les empreintes des tâches terminées dès le lancement. Le bilan refuse leur réouverture, modification ou suppression et détecte aussi l’ajout direct d’une tâche terminée. Les anciens plans sans référence initiale gardent la voie manuelle.

## Vérifications et suite

L’[audit indépendant](../../validation/20270102-114715-5b399bb/index.md) confirme les 13 liens de la [matrice](../../non-fonctionnel.md), les 52 tests ciblés dont 7 nouveaux et les 5 scénarios Git du [reçu](task-003.md). Les 500 simulations complémentaires ont donné les 10 admissions et les 490 refus attendus. La couverture JetBrains reste inconnue et facultative. Le [suivi](suivi.md) justifie la mise à jour du seul guide de développement.

Master a avancé pendant l’audit. Rejouer les changements sur la nouvelle cible, comparer les fichiers, revalider et publier la révision combinée. Une nouvelle qualification Jenkins et une nouvelle lecture indépendante sont nécessaires. La remise technique, la décision de fusion et le déploiement restent distincts.

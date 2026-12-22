# Story 001, cycle 008 — GO, RENDRE

Les six critères sont validés. L’[audit](../../validation/2026-12-20-1749-494158b/index.md) lève les deux réserves du [cycle 007](../007/bilan.md).

## Réalisé

Les deux tâches [prévues](plan.json) sont terminées sans échec ni report.

- [038](task-038.md) résout M28. Le client TypeScript exige désormais l’ETag courant pour modifier un projet ou une action, ajouter ou retirer un lien. Les [quatre omissions](../../../../../build/M28/omissions.log) échouent à la compilation comme attendu.
- [039](task-039.md) résout M19. Après un transfert concurrent et un refus 412, le formulaire conserve le brouillon, exclut le nouveau projet principal et exige un nouveau choix. Au clavier à 320 px, une seule liaison aboutit.

## Vérifié

71 tests Java dont 59 ciblés, 39 Vitest et 29 [Chromium](../../../../../build/validation/iac-ui-f39e98b86b6e/html/index.html) réussis. Build, TypeScript et lint réussis. Six analyses axe sans violation. Plusieurs revues ont partagé leurs contextes. Exemples HTTP et redémarrage persistant non rejoués. Charge, voix, zoom natif et tactile non testés.

## Suite

Aucun constat ouvert ni tâche restante. La [décision finale](resultat.json) rend la main à l’équipe pour examiner les fichiers non suivis avant intégration. Le [suivi](suivi.md) consigne les étapes réalisées.

# Story 001, cycle 001 — NO GO, CONTINUER

Certaines lectures contournent la passerelle obligatoire. [B04](../../validation/2026-12-20-1316-494158b/B04.md) bloque le critère 4. Les 13 constats de [11 h 10](../../validation/2026-12-20-1110-494158b/index.md) sont résolus sur les scénarios vérifiés.

## Réalisé

Les 12 tâches [prévues](plan.json), 005 à 016, sont [clôturées](suivi.md) sans échec ni report. On peut modifier un projet, protéger le brouillon en changeant de projet et reprendre volontairement après conflit. Le rejeu contrôle les droits et restitue la réponse initiale. Le journal détaille les modifications. La navigation clavier et la lisibilité sur petit écran progressent.

## Vérifié

L’[audit de 13 h 16](../../validation/2026-12-20-1316-494158b/index.md) confirme B01–B03 et M01–M10 résolus. Les 27 tests Java, 12 Vitest et 16 Chromium réussissent sans omission. Build, TypeScript et ESLint passent. Six contrôles axe ne signalent aucune violation.

Le [redémarrage](task-008.md) et la [régénération du client](task-015.md) reposent sur les reçus. Le [texte agrandi](task-012.md) a été simulé en CSS. Zoom natif et lecteur d’écran restent à vérifier. Plusieurs revues de l’audit ont partagé leurs contextes.

## Reste à faire

Sept tâches nouvelles, aucun réemploi.

- P0, sans dépendance — fix_droits 017, lectures B04. fix_interface 018, confirmer le risque d’écrasement à la resélection B05.
- P1 — fix_interface 019 après 018, perte de saisie M11. fix_backend 020–022 après 017, confirmer les conflits M12 et entrées invalides M13, corriger le cumul de rôles M14.
- P2, sans dépendance — fix_outillage 023, qualifier les [sept alertes npm](task-013.md) M15.

Le [résultat](resultat.json) prévoit de poursuivre après ce [bilan](bilan.md) avec la [tâche 017](../../story/task-017.md).

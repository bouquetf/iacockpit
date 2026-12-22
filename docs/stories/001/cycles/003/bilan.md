# Story 001, cycle 003 — GO avec réserves, RENDRE_AVEC_RESERVES

Les six critères passent. Le verdict du [cycle 002](../002/bilan.md) reste inchangé. L’[audit de 15 h 14](../../validation/2026-12-20-1514-494158b/index.md) confirme la résolution de M16 à M19.

## Réalisé

Les quatre [tâches prévues](plan.json) sont [clôturées](suivi.md) sans échec ni report. Deux commandes simultanées sur un lien produisent [une seule écriture](task-024.md). Une lecture des actions en erreur peut être [relancée sans perdre le brouillon](task-025.md). La planification [accepte 50 caractères et refuse 51](task-026.md). Le [sélecteur de liaison](task-027.md) exclut le projet principal.

## Vérifié

61 tests Java, 18 Vitest et 19 [Chromium](../../../../../build/validation/iac-ui-334c16e950b0/html/index.html) réussis sans omission. Build, TypeScript et ESLint réussis. Six analyses axe sans violation. Deux contextes partagés entre revues. Redémarrage persistant, génération du client et exemples HTTP non rejoués pendant l’audit. Annonces vocales non vérifiées.

## Reste à faire

Quatre [réserves](reserves.md) nouvelles à reproduire, confiées à fix_interface, sans dépendance ni réemploi.

- P1 M20/028 — risque de doublon après perte de réponse. Aucun doublon observé.
- P2 M21/029 — préserver le prochain nom saisi.
- P2 M22/030 — signaler les erreurs de lecture des projets.
- P3 M23/031 — masquer les transitions interdites.

## Suite

La [décision](resultat.json) laisse l’intégration à l’équipe. Vérifier l’inclusion des fichiers non suivis. Après ce [bilan](bilan.md), reprendre [028](../../story/task-028.md) sur demande explicite.

# Story 001, cycle 005 — GO avec réserves, RENDRE_AVEC_RESERVES

Après le NO GO du [cycle 004](../004/bilan.md), le renommage au clavier fonctionne pour les actions annulées et terminées. L’[audit de 16 h 36](../../validation/2026-12-20-1636-494158b/index.md) valide les six critères.

## Réalisé

Les quatre [tâches prévues](plan.json) sont [clôturées](suivi.md) sans échec ni report. L’audit confirme les quatre corrections.

- [B06/032](task-032.md) Le focus reste dans le champ et le renommage persiste après actualisation.
- [M24/033](task-033.md) Une liaison sans cible est refusée sans écriture. La même clé reste utilisable.
- [M25/034](task-034.md) Deux premières planifications concurrentes produisent un seul enregistrement et un conflit explicite.
- [M26/035](task-035.md) Le choix du projet survit à une panne de liste.

## Vérifié

64 tests Java, 36 Vitest et 28 [Chromium](../../../../../build/validation/iac-ui-a611e95e6d4c/html/index.html) réussis sans échec. Build, TypeScript et ESLint réussis. Six analyses axe sans violation. Deux contextes partagés entre revues. Audit sans régénération du client, exemples HTTP ni redémarrage persistant. Voix, zoom natif et tactile non vérifiés.

## Reste à faire

Seule [réserve nouvelle M27](reserves.md), le document d’architecture indique `/openapi`, non testé, au lieu de `/q/openapi?format=json`. [036](../../story/task-036.md) créée, facultative, P3, fix_contrat, sans dépendance.

La [décision](resultat.json) clôt la boucle après ce [bilan](bilan.md). L’équipe décide de l’intégration en tenant compte des fichiers non suivis.

# Story 001, cycle 007 — GO avec réserves, RENDRE_AVEC_RESERVES

Après le NO GO du [cycle 006](../006/bilan.md), l’[audit](../../validation/2026-12-20-1719-494158b/index.md) confirme les six critères et la résolution de B07.

## Réalisé

Seule tâche [prévue](plan.json), [037](task-037.md) est terminée sans échec ni report. OpenAPI décrit désormais la création de projet en 201 avec Location et ETag. Les clients qui lisaient `violations` doivent adapter leur traitement des erreurs 400 à `InputProblem`.

## Vérifié

67 tests Java dont 55 ciblés, 38 Vitest et 28 [Chromium](../../../../../build/validation/iac-ui-e9bbb75c7f06/html/index.html) réussis. Build, TypeScript et lint réussis. Génération identique sur 33 fichiers. Six analyses axe sans violation. Deux contextes partagés entre revues. Exemples HTTP, redémarrage persistant, charge, voix, zoom natif et tactile non vérifiés pendant l’audit.

## Reste à faire

Deux nouvelles tâches [facultatives](reserves.md) sans dépendance.

- [038](../../story/task-038.md), P2, fix_contrat. M28 vise à rendre If-Match obligatoire dans les types. Le serveur l’exige déjà.
- [039](../../story/task-039.md), P3, fix_interface. M19 rouvert pour une cible potentiellement invalide après transfert concurrent et 412. Cas non reproduit dans Chromium. Le serveur interdit le cumul des rôles.

La [décision](resultat.json) rend la main après ce [bilan](bilan.md). Reprise explicite par `$story-loop-fr story 001 UI` sur master à 494158b, avec les changements locaux.

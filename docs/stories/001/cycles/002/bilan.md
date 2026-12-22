# Story 001, cycle 002 — GO avec réserves, RENDRE_AVEC_RESERVES

Après le [NO GO du cycle 001](../001/bilan.md), les six critères passent sur les scénarios obligatoires. La passerelle contrôle désormais les lectures et la resélection protège les modifications distantes.

## Réalisé

Les sept [tâches prévues](plan.json), 017 à 023, sont [clôturées](suivi.md) sans échec ni report. L’[audit de 14 h 05](../../validation/2026-12-20-1405-494158b/index.md) confirme la résolution de B04, B05 et M11 à M15. Le brouillon reste disponible après conflit. Une seule modification concurrente aboutit dans les scénarios testés. Le serveur refuse les saisies invalides testées et le cumul des rôles d’un projet. Les sept alertes npm ont disparu.

## Vérifié

50 tests [Java](task-022.md), 16 Vitest et 17 Chromium réussis, sans échec ni omission. Six contrôles axe sans violation. La revue automatique a refusé la relance Gradle pendant l’audit en raison du démarrage possible de PostgreSQL et du périmètre interprété. Les XML de 022 ont été relus, sources Java inchangées. Redémarrage et génération du client non répétés pendant cet audit, zoom natif et lecteur d’écran non testés. Plusieurs revues ont partagé leurs contextes.

## Reste à faire

Quatre [réserves](reserves.md) nouvelles, facultatives, sans dépendance ni réemploi.

- P1, fix_backend, M16/024 — tester deux commandes identiques simultanées sur un lien. L’erreur 500 reste hypothétique.
- P2, fix_interface, M17/025 — distinguer erreur de lecture et liste vide.
- P2, fix_backend, M18/026 — vérifier les limites de planification.
- P3, fix_interface, M19/027 — exclure le projet principal des cibles.

## Suite

La [décision](resultat.json) rend la main à l’équipe pour l’intégration. Après ce [bilan](bilan.md), commencer par [024](../../story/task-024.md) si les réserves sont reprises.

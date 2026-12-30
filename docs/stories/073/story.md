# Story #073 — Vérifier les mesures avant promotion

En tant que responsable de promotion, je veux pouvoir recalculer la concurrence et la saturation du candidat sur son installation afin de distinguer un zéro observé d’une absence de preuve.

## Critères d’acceptation

1. CA1. Distinguer mesure manquante, partielle et complète. Bloquer les zéros déclarés seuls, notamment les scénarios signalés de master 11 et de la PR 78 build 7. Ne modifier aucun original.
2. CA2. Rejouer hors ligne les observations de deux branches distinctes simultanées pour runner, application et navigateur. Vérifier l’isolement, les pics par branche et globaux (1 et 2 maximum), la mémoire et /tmp pour chaque rôle et tentative. Refuser toute saturation ou accès croisé. Conserver les limites de #027.
3. CA3. Lier le dossier approuvé à l’installation et au candidat exact, y compris le paquet. Bloquer les substitutions, les incohérences et les preuves anciennes incomplètes. Préserver les autres contrôles et les diagnostics expurgés.
4. CA4. Documenter la collecte et la reprise, y compris une clôture documentaire sans exemption implicite. Montrer le cas valide et les refus sur données synthétiques.

- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009

## Dépendances

[#027](../027-done/story.md) pour la qualification et [#071](../071-done/story.md) pour l’installation. Base locale 89fad75. Travail indépendant de la clôture 040.

## Tests et documentation

Tests Python isolés du contrat et de la décision, sans service, écriture Git, secret ni attestation réelle. Guide opérateur en français. Aucune qualification réelle ni modification de l’installation dans ce cycle. Voir [CI locale](../../specification/ci-cd-locale.md) et [obligations](../../specification/exigences-non-fonctionnelles.md).

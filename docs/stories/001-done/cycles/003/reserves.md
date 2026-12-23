# Réserves du cycle 003

L’[audit](../../validation/2026-12-20-1514-494158b/index.md) valide les six critères de la [story](../../story.md). Les quatre cas suivants proviennent de la lecture du code et restent à reproduire. Aucun P0 ni dépendance.

- [028](../../story/task-028.md) — P1. Une nouvelle soumission après perte de réponse pourrait produire une seconde création avec une clé différente. À vérifier en premier. Le critère 5 couvre le rejeu sous la même clé, validé côté serveur. Aucun doublon observé.
- [029](../../story/task-029.md) — P2. Le nom saisi pour un prochain projet pendant une création pourrait être effacé. La première création est confirmée avant remise à zéro, conformément au critère 6.
- [030](../../story/task-030.md) — P2. Mieux distinguer refus, panne et projet absent. La consultation autorisée demandée par le critère 1 est vérifiée. Le cas d’erreur côté actions a été traité en 025.
- [031](../../story/task-031.md) — P3. Éviter de proposer des transitions interdites. Leur refus est déjà assuré côté serveur, les transitions autorisées et la séparation des états sont vérifiées.

Ces améliorations facultatives restent ouvertes pour une reprise explicite.

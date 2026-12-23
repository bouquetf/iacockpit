# Réserves facultatives de la story 001

Comparaison des six critères de [la story](../../story.md) avec les [preuves de l’audit](../../validation/2026-12-20-1405-494158b/index.md). Aucun P0 ni dépendance. Chaque tâche reste ouverte.

- [024](../../story/task-024.md) — P1, à vérifier en premier. Les conflits sur révision périmée, le rejeu sous une même clé et la concurrence liaison/promotion sont couverts. Deux commandes simultanées identiques avec clés distinctes sur le même lien constituent une course supplémentaire. Une réponse 500 reste hypothétique. Réévaluer le critère 5 si reproduite.
- [025](../../story/task-025.md) — P2. Clarifier l’affichage après une erreur de lecture. La consultation autorisée fonctionne, le refus protège les données et le critère 6 concerne la confirmation des écritures.
- [026](../../story/task-026.md) — P2. Les champs facultatifs de planification de plus de 50 caractères sont un cas limite non reproduit. La séparation des états demandée au critère 2 est vérifiée.
- [027](../../story/task-027.md) — P3. Retirer une option invalide du sélecteur. Le refus serveur 409 empêche déjà le cumul des rôles et préserve le critère 3.

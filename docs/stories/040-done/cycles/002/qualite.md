# Matrice figée 002

Reprendre à l’identique les [contrôles 001](../001/qualite.md), la [conception](../001/conception.md) et les 23 NFR du [protocole](../001/non-fonctionnel.md). Budget propre de 120 min à partir de 00 h 44. Aucun nouveau seuil produit. [Tâche 002](plan.json) pour C1 et C3, vérifier aussi C2 dans la finale.

- R2 et R3, deux requêtes identiques en concurrence avec départ commun, réponses 201 identiques et exactement un effet par table vérifiée. PostgreSQL 17 éphémère, rapport XML.
- C1 et C3, conversions directes des requêtes et réponses 039 et 040 dans Vitest. Conserver valeurs, absences et UUID. Zéro échec ou omission sur les deux compléments.
- Même plan de validation locale, ajout de Vitest ciblé à unit. Diagnostics errors-v1, relecture puis intégration, Playwright API, réservation unique, suites entières, audit indépendant. Limites dans [la note](../../limites.md).

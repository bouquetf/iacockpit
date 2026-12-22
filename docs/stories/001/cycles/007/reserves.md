# Réserves du cycle 007

L’[audit](../../validation/2026-12-20-1719-494158b/index.md) confirme les six critères de la [story](../../story.md) et les réponses corrigées en 037. Aucun P0 ni dépendance.

- [038](../../story/task-038.md) — P2. Le paramètre If-Match est facultatif dans le schéma et les types du client. L’interface l’envoie, le serveur impose la révision et le contrat documente le refus 428. Les critères 4 et 5 sont respectés en exécution. La détection à la compilation de l’oubli de cet en-tête reste une amélioration pour les consommateurs de l’API.
- [039](../../story/task-039.md) — P3. Après transfert concurrent du projet principal par API puis réponse 412, le sélecteur pourrait proposer une cible invalide. Ce cas combiné n’a pas été reproduit dans Chromium. Le serveur refuse le cumul des rôles et conserve une seule action, ce qui satisfait le critère 3.

Les deux tâches restent ouvertes pour une reprise explicite.

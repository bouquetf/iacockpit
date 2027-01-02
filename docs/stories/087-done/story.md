# 087 – Préparer et réutiliser l’émetteur indépendant

Le précontrôle de la [PR #106](https://github.com/bouquetf/iacockpit/pull/106) nécessite un service déjà installé. Le coordinateur doit pouvoir préparer son identité une fois puis assurer sa disponibilité sans intervention répétée. La base de promotion est [073](../073-done/story.md). Le contrat réseau v1 reste autonome par rapport au client en cours de revue.

## Dépendances

La promotion repose sur [073](../073-done/story.md). Aucune dépendance à une branche non intégrée.

## Critères d’acceptation

- C1. Générer automatiquement une identité mTLS locale hors dépôt et la réutiliser à l’identique, même après redémarrage. Deux préparations concurrentes ne remplacent jamais une installation. Une identité partielle ou révoquée bloque le remplacement.
- C2. Démarrer ou réutiliser le service en boucle locale après vérification d’une habilitation indépendante valide. N’accorder aucun droit à la préparation. Un service arrêté, un ancien mandat, une autre installation ou un accès limité à l’observation ne valent pas une habilitation.
- C3. Rattacher chaque demande à la liaison exacte de la PR et à une décision indépendante, vérifier les preuves de promotion sur l’hôte, persister l’unicité des demandes et refuser toute substitution ou révocation, y compris au rejeu. Aucun droit TEST, fusion ou déploiement.
- C4. Exécuter le parcours sur des données isolées, documenter démarrage, reprise et révocation, rendre les causes exploitables sans publier de secret. Le coordinateur déclenche la préparation sans nouvelle question de routine.

- NFR: NFR-S-002 NFR-S-006 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-C-010 NFR-W-001 NFR-W-002 NFR-W-005 NFR-W-007 NFR-W-008

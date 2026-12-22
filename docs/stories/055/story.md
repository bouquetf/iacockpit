# Story #055 : Partager des données sélectionnées entre deux postes

**Lot :** 8 — extension conditionnelle

## Description

En tant qu’utilisateur, je veux choisir les champs synchronisés afin de préserver mes contextes personnel et professionnel.

## Critères d'acceptation

- [ ] Avant activation explicite, définir identifiants, champs, caches, retraits et conflits entre deux bases indépendantes. Une autorisation de synchronisation ne permet aucune transmission à un modèle distant.
- [ ] Un créneau partagé comme indisponible masque titre, notes et invités jusque dans les résultats, compteurs, journaux et réponses vocales.
- [ ] Après déconnexion et changements concurrents, exposer les conflits puis converger après arbitrage. Appliquer les révocations avant réutilisation des caches.

## Tests automatisés

- Test unitaire : projection des champs autorisés.
- Test d’intégration : deux bases isolées avec conflit et retrait.
- Test E2E : rechercher et interroger à la voix le créneau partagé.

## Documentation

- Documenter politique hors ligne et recette ACL-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux signaler mon indisponibilité sans divulguer mon agenda.

## Dépendances

- [Story #015](../015/story.md) — Rechercher des documents Google Drive autorisés.
- [Story #023](../023/story.md) — Gérer calendrier, rappels et récurrences locaux.
- [Story #004](../004/story.md) — Continuer une revue entre la voix et l’écran.

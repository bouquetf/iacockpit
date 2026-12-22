# Story #052 : Exécuter une comparaison dans un worker isolé

**Lot :** 2

## Description

En tant qu’utilisateur, je veux déléguer deux variantes afin de continuer mon travail pendant leur comparaison.

## Critères d'acceptation

- [ ] Le worker Quarkus distinct réclame une tâche compatible et lance le harnais dans un exécuteur isolé. Distinguer profil absent, worker occupé et inférence indisponible.
- [ ] Utiliser uniquement la passerelle sans accès direct à la base métier, au runner, au socket Docker ou aux autres espaces. Arrêter la passerelle interdit tout contournement.
- [ ] Conserver profil, skill, entrées épinglées et rapport validé liés à la tentative malgré un changement Git. Aucun index documentaire requis.

## Tests automatisés

- Test unitaire : compatibilité des capacités et schéma du résultat.
- Test d’intégration : isolation réseau et reprise après arrêt du worker.
- Test E2E : affecter la comparaison hors Internet et consulter le bon rapport.

## Documentation

- Documenter déploiement du worker et diagnostic GW-02, SKL-01, GPU-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Le résultat correspond aux variantes que j’ai confiées.

## Dépendances

- [Story #051](../051/story.md) — Confier une tâche durable et retrouver son état.

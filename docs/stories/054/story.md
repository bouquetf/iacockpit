# Story #054 : Inspecter et reprendre un workflow à plusieurs branches

**Lot :** 2

## Description

En tant qu’utilisateur, je veux voir les dépendances et décisions ouvertes afin de débloquer le bon agent.

## Critères d'acceptation

- [ ] Le graphe React Flow montre étapes, agents, états et dépendances dès que plusieurs étapes sont actives. Une liste équivalente est accessible au clavier.
- [ ] Suspendre une branche en attente d’une décision humaine laisse progresser une branche indépendante.
- [ ] Après reconnexion, restaurer le point d’attente. Seule une réponse autorisée sur la bonne révision relance la branche.

## Tests automatisés

- Test unitaire : validation du graphe et des préconditions.
- Test d’intégration : deux branches dont une suspendue.
- Test E2E : reprendre après reconnexion et vérifier une seule transition.

## Documentation

- Documenter lecture du graphe et décisions humaines dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je vois ce qui progresse et ce qui attend mon intervention.

## Dépendances

- [Story #053](../053/story.md) — Revenir à une comparaison depuis sa notification.

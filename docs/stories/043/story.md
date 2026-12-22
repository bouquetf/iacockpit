# Story #043 : Transformer une conversation en modèle vérifié

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux partir de mes exemples afin de construire un modèle avec les deux agents.

## Critères d'acceptation

- [ ] Le premier agent examine la définition autorisée et distingue réutilisation, ajout et modification. La proposition reste éditable.
- [ ] Le second confronte la même révision aux exemples et signale une cardinalité incompatible en nommant la relation.
- [ ] Comparer, corriger, faire revérifier puis accepter ou abandonner dans le cockpit. Seule la révision validée peut être publiée.

## Tests automatisés

- Test unitaire : association des objections à une révision.
- Test d’intégration : deux profils contrôlés sur un exemple contradictoire.
- Test E2E : décrire un domaine, corriger la relation puis approuver la proposition.

## Documentation

- Documenter conversation, objections et publication MOD-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux construire le modèle sans écrire de schéma technique.

## Dépendances

- [Story #038](../038/story.md) — Faire coopérer deux agents avant ma décision.
- [Story #041](../041/story.md) — Publier une définition approuvée.

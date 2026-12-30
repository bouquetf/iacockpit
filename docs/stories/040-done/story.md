# Story #040 : Définir les relations et leurs cardinalités

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux relier mes types afin de retrouver les objets associés.

## Critères d'acceptation

- [ ] Déclarer source, cible et nombres de liens autorisés, y compris plusieurs cibles pour une même source.
- [ ] Signaler une cible inexistante, inaccessible ou une cardinalité contradictoire sans révéler de données interdites.
- [ ] Restituer les relations du brouillon après rechargement et expliquer quel exemple enfreint une contrainte.

## Tests automatisés

- Test unitaire : bornes et types compatibles.
- Test d’intégration : contrôle des liens entre périmètres.
- Test E2E : décrire deux entretiens associés à une candidature et corriger une borne trop basse.

## Documentation

- Documenter relations et exemples MOD-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Le modèle exprime les liens réels entre mes objets.

## Dépendances

- [Story #039](../039-done/story.md) — Décrire les types de mon domaine.

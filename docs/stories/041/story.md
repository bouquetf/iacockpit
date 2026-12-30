# Story #041 : Publier une définition approuvée

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux comparer et approuver une version afin de contrôler son activation.

## Critères d'acceptation

- [ ] Présenter la définition, ses différences, sa révision de départ et les objets concernés. Autoriser le refus sans effet.
- [ ] Publier la révision explicitement approuvée après contrôle serveur des droits et contraintes. Bloquer les changements nécessitant une migration non préparée.
- [ ] Deux publications concurrentes produisent une seule version active. Conserver auteur, décision et résultat dans le journal.

## Tests automatisés

- Test unitaire : calcul des différences et refus.
- Test d’intégration : conflit de versions et rejeu idempotent.
- Test E2E : publier par API et relire la version après redémarrage.

## Documentation

- Documenter cycle de publication et conflits MOD-01 et CONC-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux distinguer la définition active d’une proposition.

## Dépendances

- [Story #040](../040-done/story.md) — Définir les relations et leurs cardinalités.

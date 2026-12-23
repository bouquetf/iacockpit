# Story #030 : Construire le serveur depuis un projet Gradle multi-modules

**Lot :** Transition Gradle

## Description

En tant que mainteneur, je veux produire le cockpit avec une commande racine afin de pouvoir isoler ses composants.

## Critères d'acceptation

- [x] Le wrapper découvre l’application Quarkus et ses bibliothèques. Les conventions Java 25 communes sont partagées et les dépendances restent acycliques.
- [x] Le build racine compile le client npm, assemble le serveur avec ses ressources et produit le contrat OpenAPI sans changement fonctionnel.
- [x] Depuis un clone propre, Docker Compose démarre le paquet et PostgreSQL. Aucun module métier supplémentaire ne demande un conteneur.

## Tests automatisés

- Test unitaire : conventions appliquées aux sous-projets.
- Test d’intégration : comparer contrat, migrations et ressources empaquetées avant et après découpage.
- Test E2E : créer puis retrouver un projet et une action après redémarrage.

## Documentation

- Documenter commandes racine, ciblage des modules et chemins Docker dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Le même cockpit reste installable après réorganisation.

## Dépendances

- [Story #001](../001-done/story.md) — Créer et retrouver projets et actions.

## Validation

[GO du cycle 002](validation/2026-12-23-0127-bd9d74e/index.md) et [guide de construction](../../functional/030.md).

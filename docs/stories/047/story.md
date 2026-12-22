# Story #047 : Configurer les états et les suites d’une décision

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux définir les transitions autorisées afin de conserver les résultats et les attentes.

## Critères d'acceptation

- [ ] Le modèle distingue états, transitions, motifs et conditions. Une transition interdite ne produit aucune écriture.
- [ ] Sur un exemple, clore un créneau avec résultat partiel et conserver l’action ouverte ou ajouter un suivi lié. Conserver le motif d’annulation.
- [ ] Une attente décrit dépendance, signal et relance facultative sans écoute automatique. Le rejeu ne duplique ni résultat ni suivi.

## Tests automatisés

- Test unitaire : transitions et motifs obligatoires.
- Test d’intégration : rejouer une clôture avec suivi et vérifier le journal.
- Test E2E : consigner une réalisation partielle et retrouver le suivi.

## Documentation

- Documenter états, résultats et attentes UC-03 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je distingue une séance terminée du travail encore ouvert.

## Dépendances

- [Story #045](../045/story.md) — Saisir des données dans des formulaires générés.

# Story #045 : Saisir des données dans des formulaires générés

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux un formulaire adapté à chaque type afin de saisir mes données sans développement.

## Critères d'acceptation

- [ ] React déduit champs, choix, liens accessibles et libellés de la version publiée sans régénérer le client.
- [ ] Les erreurs sont associées au champ, accessibles au clavier, et les saisies valides restent visibles.
- [ ] Une version périmée demande une relecture. Seule la confirmation serveur annonce une sauvegarde.

## Tests automatisés

- Test unitaire : sélection des composants.
- Test d’intégration : refus serveur et conservation de la saisie.
- Test E2E : Playwright et axe sur un type inédit avec puis sans champ requis.

## Documentation

- Documenter formulaires et erreurs MOD-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Un type nouvellement publié est immédiatement utilisable.

## Dépendances

- [Story #027](../027-done/story.md) — Décider sur des preuves complètes liées au candidat.
- [Story #042](../042/story.md) — Manipuler des objets selon le modèle publié.

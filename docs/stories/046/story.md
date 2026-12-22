# Story #046 : Explorer des listes et reprendre une revue

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux filtrer et parcourir mes objets afin de décider de la suite.

## Critères d'acceptation

- [ ] Les colonnes, filtres par valeur, période, état et relation et liens stables utilisent la définition publiée. Les vues ouvertes et rechargées convergent.
- [ ] Sur un modèle d’essai, Aujourd’hui présente une ligne par échéance, statut lisible sans couleur, créneau, ordre et contexte ou tiret. Les éléments terminés sont facultatifs.
- [ ] Avancer sur demande et garder le curseur pendant une consultation. Exposer date, filtre, ordre et ligne pour la reprise.

## Tests automatisés

- Test unitaire : borne stricte avant 19 h excluant 19 h et le soir imprécis.
- Test d’intégration : pagination, droits et filtres combinés.
- Test E2E : parcourir deux domaines et ouvrir un objet lié au clavier.

## Documentation

- Documenter filtres et revue UC-01, UC-02 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je retrouve la bonne ligne sans écran spécifique à chaque domaine.

## Dépendances

- [Story #045](../045/story.md) — Saisir des données dans des formulaires générés.

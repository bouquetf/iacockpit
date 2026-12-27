# Story #039 : Décrire les types de mon domaine

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux définir les propriétés de mes objets afin de structurer un besoin inédit.

## Critères d'acceptation

- [ ] Dans un projet autorisé, créer et relire un brouillon nommé contenant plusieurs types avec identifiants stables.
- [ ] Définir texte, nombre, date et choix, caractère obligatoire et valeurs admises. Signaler les doublons et incompatibilités par propriété.
- [ ] Le contrat générique accepte un nom inconnu à la compilation sans nouvelle route ni reconstruction. Un brouillon ne modifie pas les données actives.

## Tests automatisés

- Test unitaire : contraintes sur types et valeurs.
- Test d’intégration : persistance JSONB et isolation de deux projets.
- Test E2E : créer par API deux types inédits et retrouver le brouillon.

## Documentation

- Documenter exemples de définitions et erreurs MOD-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux décrire mes objets avec mon vocabulaire.

## Dépendances

- [Story #031](../031-done/story.md) — Partager les contrôles d’accès et de révision.
- [Story #032](../032-done/story.md) — Retrouver ses espaces de travail indépendamment des actions.

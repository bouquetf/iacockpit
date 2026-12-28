# Story #035 : Choisir des profils de projet et d’agents versionnés

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux identifier les rôles qui interviennent afin de comprendre qui peut agir sur mon projet.

## Critères d'acceptation

- [ ] À la création ou reprise, choisir un profil de conduite Git décrivant étapes, rôles, revues et décisions humaines.
- [ ] Valider les manifestes YAML par JSON Schema avec capacités, entrées, sorties, ressources, skills, modèles et harnais compatibles. Identifier les deux agents du MVP.
- [ ] Un profil invalide ou incompatible est signalé sans lancer de traitement. Un changement de version reste explicite.

## Tests automatisés

- Test unitaire : rejet des manifestes incomplets.
- Test d’intégration : résoudre deux révisions Git et filtrer les profils selon le projet.
- Test E2E : associer un profil puis vérifier sa révision après redémarrage.

## Documentation

- Documenter publication des manifestes et choix des profils dans le guide de la story.
- Voir la [spécification](../../../../specification/specification.md) et la [référence](../../../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Les responsabilités restent vérifiables quand les configurations changent.

## Dépendances

- [Story #032](../../../032-done/story.md) — Retrouver ses espaces de travail indépendamment des actions.

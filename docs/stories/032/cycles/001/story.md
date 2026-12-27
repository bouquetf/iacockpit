# Story #032 : Retrouver ses espaces de travail indépendamment des actions

**Lot :** Transition Gradle

## Description

En tant qu’utilisateur, je veux gérer mes projets même sans action afin de préparer un nouveau domaine.

## Critères d'acceptation

- [ ] Le module workspace crée et modifie un projet vide avec identité et révision stables. Il expose un contrat de rattachement indépendant du type métier.
- [ ] Le serveur compose les routes transversales. Le module projet ne dépend plus des services ou DTO d’action.
- [ ] Les projets existants gardent identifiants, droits et liens. L’incubation, la pause, la reprise et la clôture conservent les références. Un projet interdit ne peut être référencé.

## Tests automatisés

- Test unitaire : validation de référence projet.
- Test d’intégration : charger les projets existants et contrôler les dépendances Gradle.
- Test E2E : créer un projet vide, renommer puis rouvrir le projet historique.

## Documentation

- Documenter cycle du projet et contrat de rattachement UC-06 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux commencer un projet sans adopter un modèle prédéfini.

## Dépendances

- [Story #031](../031-done/story.md) — Partager les contrôles d’accès et de révision.

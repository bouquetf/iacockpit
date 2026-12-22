# Story #042 : Manipuler des objets selon le modèle publié

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux enregistrer et filtrer des objets liés afin de travailler sans dépendre de l’IA.

## Critères d'acceptation

- [ ] Le contrat OpenAPI générique crée, consulte, modifie et filtre les objets par valeur et relation avec identifiant et révision stables.
- [ ] Le serveur applique la version publiée, les champs obligatoires, les choix et les cardinalités pour l’utilisateur comme pour un agent.
- [ ] Refuser les liens interdits et les écritures périmées. Rendre les données confirmées accessibles après redémarrage sans inférence.

## Tests automatisés

- Test unitaire : validation des valeurs et références.
- Test d’intégration : persistance des objets et concurrence sur les liens.
- Test E2E : saisir par API des objets liés et les retrouver sans runner.

## Documentation

- Documenter contrat des instances et filtres MOD-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Les mêmes garanties s’appliquent à chaque domaine.

## Dépendances

- [Story #041](../041/story.md) — Publier une définition approuvée.

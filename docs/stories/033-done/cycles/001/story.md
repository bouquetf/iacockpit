# Story #033 : Préserver les actions existantes pendant la transition

**Lot :** Transition Gradle

## Description

En tant qu’utilisateur, je veux continuer à modifier mes actions pendant la migration afin de garder mes engagements à jour.

## Critères d'acceptation

- [ ] Isoler les services et routes spécifiques dans un module historique consommant un contrat projet minimal convenu avec workspace. Aucune dépendance du noyau vers Action.
- [ ] Conserver API, client généré, historique, idempotence et rattachements multiples. Inventorier champs et liens à reprendre en migration.
- [ ] Une base peuplée reste lisible et modifiable sans créer une seconde copie active.

## Tests automatisés

- Test unitaire : correspondance des états historiques.
- Test d’intégration : comparer les réponses et le journal sur une base peuplée.
- Test E2E : rejouer le parcours de la PR avec deux projets et une seule action partagée.

## Documentation

- Documenter contrat de compatibilité et inventaire des données dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Le découpage préserve les usages déjà livrés.

## Dépendances

- [Story #031](../031-done/story.md) — Partager les contrôles d’accès et de révision.

# Story #038 : Faire coopérer deux agents avant ma décision

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux faire relire une proposition afin de décider sur la bonne révision.

## Critères d'acceptation

- [ ] Le profil de conduite enchaîne deux rôles distincts dans Quarkus. Le vérificateur reçoit exactement la sortie versionnée du premier et les exemples autorisés.
- [ ] Afficher étape, contributions et objections. Une correction invalide l’avis précédent et déclenche une nouvelle vérification.
- [ ] La décision humaine porte sur une révision précise. Abandon ou panne conserve l’état publié. Une reprise ne duplique pas la décision.

## Tests automatisés

- Test unitaire : obsolescence de l’avis.
- Test d’intégration : interrompre le second rôle puis reprendre la même tentative logique.
- Test E2E : corriger une proposition et refuser sa seconde révision.

## Documentation

- Documenter transfert entre profils et validation humaine dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je garde le dernier mot sur chaque changement.

## Dépendances

- [Story #037](../037/story.md) — Suivre une session interactive isolée.

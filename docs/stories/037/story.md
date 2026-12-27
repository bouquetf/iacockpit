# Story #037 : Suivre une session interactive isolée

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux lancer un agent dans mon projet afin de recevoir un résultat attribué.

## Critères d'acceptation

- [ ] Une affectation explicite ouvre une tentative avec profil, harnais interchangeable, modèle et entrées versionnées. La préparation seule ne lance rien.
- [ ] Le harnais reçoit les seuls outils et données autorisés via la passerelle. Enregistrer étape, tentative, références et fin réelle.
- [ ] Un résultat incompatible avec le schéma de sortie ou une interruption est visible et ne fait pas progresser le workflow.

## Tests automatisés

- Test unitaire : validation de sortie et transitions.
- Test d’intégration : harnais simulé avec outil interdit puis résultat invalide.
- Test E2E : lancer une session locale et retrouver sa contribution après reconnexion.

## Documentation

- Documenter contrat du harnais, états et erreurs dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je sais quel agent a réellement produit un résultat exploitable.

## Dépendances

- [Story #034](../034-done/story.md) — Dialoguer avec un modèle local sans sortie implicite.
- [Story #036](../036/story.md) — Retrouver les consignes réellement utilisées.

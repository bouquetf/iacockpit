# Story #050 : Valider la plateforme sur un domaine inédit et sur mes engagements

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux éprouver la plateforme sur deux usages afin de vérifier son adaptabilité.

## Critères d'acceptation

- [ ] Choisir à la recette un domaine absent du dépôt. Deux agents proposent et vérifient deux types liés avec champ obligatoire. Après accord, créer, filtrer et refuser une saisie incomplète sans code ni redéploiement.
- [ ] Ajouter un champ obligatoire, provoquer un échec puis corriger et migrer. Vérifier valeurs, identités, liens et nouveau formulaire. Couper l’inférence puis consulter et saisir.
- [ ] Dans Carrière et le cockpit, saisir quelques engagements du Space, reporter, changer de projet, redémarrer Compose et retrouver brouillon, position et occurrence unique.

## Tests automatisés

- Test unitaire : comparaison des instantanés avant et après.
- Test d’intégration : contrôler versions, droits et journal sur deux domaines.
- Test E2E : Playwright paramétré sur un domaine inédit et la revue hors Internet avec agents locaux préchargés.

## Documentation

- Documenter procédure reproductible et preuves MOD-01 et MOD-02 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux adopter le cockpit pour un besoin qui n’avait pas été anticipé.

## Dépendances

- [Story #002](../002/story.md) — Changer de projet et reprendre son contexte.
- [Story #003](../003/story.md) — Préserver et restaurer les données locales.
- [Story #049](../049/story.md) — Reprendre les actions existantes dans le modèle de pilotage.

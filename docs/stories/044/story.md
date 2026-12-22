# Story #044 : Faire évoluer un modèle peuplé sans perte

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux compléter les données avant migration afin de préserver mes objets.

## Critères d'acceptation

- [ ] Présenter les objets affectés, la règle proposée et les valeurs manquantes pour un nouveau champ obligatoire. Permettre de les compléter avant accord.
- [ ] Revérifier droits et révisions. Une migration incomplète ou interrompue laisse définition, valeurs et liens précédents accessibles.
- [ ] Après correction et approbation, publier définition et données dans la même transaction. Préserver identifiants, liens et journal de chaque tentative.

## Tests automatisés

- Test unitaire : détection des valeurs manquantes.
- Test d’intégration : injecter une panne à mi-migration sur PostgreSQL et vérifier le retour arrière.
- Test E2E : corriger les valeurs, publier et relire les objets hors inférence.

## Documentation

- Documenter préparation, erreurs et reprise MOD-02 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux changer mon modèle sans ressaisir tout l’historique.

## Dépendances

- [Story #042](../042/story.md) — Manipuler des objets selon le modèle publié.
- [Story #043](../043/story.md) — Transformer une conversation en modèle vérifié.

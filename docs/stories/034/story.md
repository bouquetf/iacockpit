# Story #034 : Dialoguer avec un modèle local sans sortie implicite

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux obtenir une réponse locale afin de conserver mes données sur le poste.

## Critères d'acceptation

- [ ] Seul l’adaptateur Quarkus REST Client joint Docker Model Runner par la passerelle. Une requête en français utilise le modèle préchargé identifié.
- [ ] Sans Internet le dialogue fonctionne. Si le runner est arrêté, afficher l’indisponibilité sans repli distant. Les données publiées restent accessibles.
- [ ] Relever latence, mémoire et backend CPU ou GPU réellement utilisé sans enregistrer le contenu sensible.

## Tests automatisés

- Test unitaire : traduction des erreurs et délais.
- Test d’intégration : simuler la coupure du runner et interdire tout autre fournisseur.
- Test E2E : échanger hors Internet avec le runner préchargé et vérifier les diagnostics.

## Documentation

- Documenter préchargement, mesures et dépannage GPU-01 et LOCAL-02 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je maîtrise la destination de mes demandes.

## Dépendances

- [Story #031](../031-done/story.md) — Partager les contrôles d’accès et de révision.

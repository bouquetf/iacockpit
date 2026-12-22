# Story #051 : Confier une tâche durable et retrouver son état

**Lot :** 2

## Description

En tant qu’utilisateur, je veux quitter une session après affectation afin de suivre la tâche plus tard.

## Critères d'acceptation

- [ ] Seule l’affectation explicite inscrit tâche, versions, droits, entrées et tentatives en PostgreSQL. Une relance conserve le résultat initial si la commande est identique.
- [ ] Attribuer le rang par ressource à l’admission. Réclamer la première commande admissible sous bail avec SKIP LOCKED. Un travail bloqué sur A laisse progresser B.
- [ ] Avant un effet externe, consigner intention et clé. Après réponse perdue, rapprocher la cible ou afficher « à vérifier » sans nouvelle soumission automatique.

## Tests automatisés

- Test unitaire : éligibilité et expiration du bail.
- Test d’intégration : deux consommateurs concurrents, panne et reprise de file.
- Test E2E : fermer le client puis constater le blocage de A et la progression de B.

## Documentation

- Documenter file, tentatives et reprise CONC-02 et REC-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Mes tâches survivent à la fermeture du cockpit sans répéter un effet incertain.

## Dépendances

- [Story #003](../003/story.md) — Préserver et restaurer les données locales.
- [Story #038](../038/story.md) — Faire coopérer deux agents avant ma décision.

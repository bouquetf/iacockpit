# Story #031 : Partager les contrôles d’accès et de révision

**Lot :** Transition Gradle

## Description

En tant que responsable du poste, je veux que chaque opération passe par les mêmes contrôles afin de protéger mes données.

## Critères d'acceptation

- [ ] Isoler les identifiants et révisions dans foundation et les politiques dans gateway. Les modules métier consomment des contrats sans dépendance inverse. Fixer le contrat minimal de référence projet utilisé par les deux extractions suivantes.
- [ ] Les alias d’une ressource partagent droits et arbitrage. Une panne ferme l’accès. Aucun accès direct aux adaptateurs depuis une route métier.
- [ ] Contrôler la révision à l’écriture. Valider ensemble résultat, audit et événement durable. Un rejeu restitue le résultat initial.

## Tests automatisés

- Test unitaire : résolution des alias et refus par défaut.
- Test d’intégration : deux écritures concurrentes sur PostgreSQL, une seule révision gagnante et un seul événement.
- Test E2E : couper la passerelle puis tenter une modification depuis le client.

## Documentation

- Documenter frontières, conflits et rejeu, GW-01, GW-02 et CONC-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Les futures routes ne contournent pas les protections de mes projets.

## Dépendances

- [Story #030](../030-done/story.md) — Construire le serveur depuis un projet Gradle multi-modules.

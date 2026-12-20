# Story #001 : Créer et retrouver projets et actions

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur unique du cockpit local, je veux créer et organiser mes projets et actions afin de disposer d’un socle fiable pour piloter mes engagements.

## Critères d'acceptation

- [ ] Je peux créer, consulter et modifier un projet et ses actions ; les premiers projets et engagements peuvent être saisis manuellement.
- [ ] Chaque projet et action possède un identifiant stable ; l’état d’une action est distinct de celui de ses échéances.
- [ ] Une action peut être rattachée à un projet principal et, si nécessaire, référencée depuis un autre contexte sans être dupliquée.
- [ ] Les opérations passent par la passerelle, appliquent les droits et la révision attendue, et journalisent l’acteur local, la date, l’objet et les valeurs pertinentes.
- [ ] Une commande rejouée avec la même clé d’idempotence ne crée pas de doublon ; une écriture fondée sur une révision périmée signale un conflit sans écraser la version courante.
- [ ] L’interface ne présente une création ou modification comme réussie qu’après confirmation de son enregistrement.

## Tests automatisés

- Test unitaire : validation des états et des liens projet-action, ainsi que des transitions autorisées.
- Test d’intégration : contrôle de droits, journalisation, conflit de révision et rejeu idempotent via la passerelle.
- Test E2E : créer deux projets et leurs actions, modifier une action et vérifier les identifiants et états affichés après rechargement.

## Documentation

- Mettre à jour le guide de gestion des projets et actions et le contrat OpenAPI si nécessaire.
- Référence : [spécification du cockpit](../../specification/specification.md), sections « Fonctionnalités principales du MVP » et « Modèle métier minimal » ; [architecture de référence](../../reference/specification-cockpit-local.md), UC-06.

## Valeur utilisateur

Les projets réels peuvent être amorcés sans intégration externe, et les actions restent identifiables au fil des changements.

## Dépendances

- Aucune story préalable ; s’appuie sur le socle Quarkus, PostgreSQL et passerelle du lot 1 décrit dans la spécification.
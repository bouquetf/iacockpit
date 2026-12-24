# Story #001 : Créer et retrouver projets et actions

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur unique du cockpit local, je veux créer et organiser mes projets et actions afin de disposer d’un socle fiable pour piloter mes engagements.

## Critères d'acceptation

- [x] Je peux créer, consulter et modifier un projet et ses actions ; les premiers projets et engagements peuvent être saisis manuellement.
- [x] Chaque projet et action possède un identifiant stable ; l’état d’une action est distinct de celui de ses échéances.
- [x] Une action peut être rattachée à un projet principal et, si nécessaire, référencée depuis un autre contexte sans être dupliquée.
- [x] Les opérations passent par la passerelle, appliquent les droits et la révision attendue, et journalisent l’acteur local, la date, l’objet et les valeurs pertinentes.
- [x] Une commande rejouée avec la même clé d’idempotence ne crée pas de doublon ; une écriture fondée sur une révision périmée signale un conflit sans écraser la version courante.
- [x] L’interface ne présente une création ou modification comme réussie qu’après confirmation de son enregistrement.

## Validation du 22 décembre 2026

**GO avec réserves.** Les six critères sont satisfaits et les 64 tâches sont closes. Voir le [bilan du cycle 020](cycles/020/bilan.md) et son [audit](validation/20261222-010440-a9341fc/index.md).

Après les deux correctifs de la [PR nº 1](https://github.com/bouquetf/iacockpit/pull/1), le contenu testé sur `f813279` est identique à celui de `master` à `8661456`. Les huit fichiers signalés par l’audit sont suivis. La validation finale a réussi avec 99 tests Java, 76 tests Vitest et 39 parcours Chromium, dont six contrôles axe sans violation.

En cas de perte de réponse, une nouvelle tentative identique depuis le formulaire resté ouvert évite une double modification. Après rechargement, vérifiez la version enregistrée avant de réessayer. Refuser d’abandonner la cible d’un lien conserve la sélection et le brouillon.

Les essais manuels au lecteur d’écran, au zoom natif et au tactile restent à compléter. Les réserves sur les inspections et la prise en charge bêta d’OpenAPI 3.1 restent documentées dans l’audit.

[Guide utilisateur](../../functional/001.md) · [Nouveautés](../../../CHANGELOG.md)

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
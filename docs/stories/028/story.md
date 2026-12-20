# Story #028 : Gérer calendrier, rappels et récurrences locaux

**Lot :** 6 — socle local des événements

## Description

En tant qu’utilisateur, je veux gérer mes rendez-vous, indisponibilités, rappels et récurrences dans un calendrier local afin de retrouver les mêmes échéances dans l’agenda et les vues du cockpit.

## Critères d'acceptation

- [ ] Je peux consulter, créer et modifier un rendez-vous ou une indisponibilité avec date, heure/plage, fuseau et durée lorsqu’ils sont connus ; un rendez-vous peut être lié à une action de préparation et à ses notes autorisées.
- [ ] Les chevauchements sont détectés et présentés sans effacer ni fusionner automatiquement les événements ; les vues agenda et cockpit s’appuient sur les mêmes occurrences confirmées.
- [ ] Une récurrence conserve une identité stable, sa règle, son fuseau et ses exceptions ; chaque occurrence peut être reportée ou clôturée sans modifier indûment les autres.
- [ ] Un rappel est lié à une échéance ou un rendez-vous ; un report ou une clôture actualise les rappels concernés et ne crée pas une seconde occurrence lors d’un rejeu.
- [ ] Les notifications du MVP de cette capacité sont consultables dans la boîte de réception locale, renvoient à l’objet source et indiquent leur état ; les préférences et canaux supplémentaires sont configurables ultérieurement.
- [ ] Les écritures sont idempotentes, vérifient la révision attendue et passent par la passerelle ; les droits des notes professionnelles ne sont pas élargis par la vue agenda.

## Tests automatisés

- Test unitaire : fuseaux, plages, récurrences, exceptions et ajustement des rappels lors d’un report.
- Test d’intégration : cohérence des vues, rejeu idempotent et conflit de révision.
- Test E2E : créer un rendez-vous avec indisponibilité englobante, ajouter un rappel, déplacer l’occurrence et vérifier l’agenda, l’échéance et la notification.

## Documentation

- Documenter fuseaux et chevauchements, règles de récurrence, rappels, état des notifications et limites des canaux disponibles.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), modèle métier (rendez-vous, calendrier, rappel, récurrence) et UC-09, UC-10, UC-13.

## Valeur utilisateur

Les rendez-vous et les échéances partagent une planification cohérente, tandis que leurs occurrences et notifications restent traçables.

## Dépendances

- Stories #001, #002 et #004 — projets, vues et échéances/report.
- Story #007 — persistance et reprise locales.
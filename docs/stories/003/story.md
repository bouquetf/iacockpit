# Story #003 : Suivre une attente et consigner un résultat

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux consigner le résultat d’une action ou la placer en attente afin de garder une trace exacte de ce qui est fait et de ce qui reste à vérifier.

## Critères d'acceptation

- [ ] Je peux consigner une action réalisée, annulée ou partiellement réalisée avec le résultat ou le motif communiqué ; le statut enregistré est distinct de celui de son échéance.
- [ ] Une vérification restante peut devenir une action de suivi distincte, liée à l’action d’origine et laissée ouverte.
- [ ] Une action en attente affiche sa dépendance ou le signal attendu et, si elle existe, une date de relance ; aucune écoute automatique n’est activée au lot 1.
- [ ] La vue En attente permet d’ouvrir l’action et le projet associés et de retrouver la dernière décision confirmée.
- [ ] Toute clôture ou mise à jour est journalisée ; le rejeu idempotent n’ajoute ni deuxième résultat ni action de suivi en double.
- [ ] En cas d’échec ou de conflit, l’interface conserve l’état confirmé, indique ce qui reste à reprendre et n’affirme pas que l’action est enregistrée.

## Tests automatisés

- Test unitaire : transitions de résultat et création conditionnelle d’une action de suivi.
- Test d’intégration : autorisation, historique et rejeu idempotent d’une clôture partielle.
- Test E2E : placer une action en attente, la retrouver dans la vue, consigner un résultat partiel et vérifier la suite ouverte liée.

## Documentation

- Documenter les motifs de clôture, la vue En attente et le suivi manuel.
- Référence : [spécification du cockpit](../../specification/specification.md), « Projets et actions » et « Revue écrite et vues » ; [architecture de référence](../../reference/specification-cockpit-local.md), UC-03 et UC-08.

## Valeur utilisateur

Un résultat partiel ne fait pas disparaître le travail de suivi et l’utilisateur peut reprendre une attente sans automatisation prématurée.

## Dépendances

- Story #001 — objets projet et action.
- Story #002 — accès aux vues et à la revue.
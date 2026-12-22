# Story #053 : Revenir à une comparaison depuis sa notification

**Lot :** 2

## Description

En tant qu’utilisateur, je veux retrouver une décision après reconnexion afin de changer de projet sans perdre ma place.

## Critères d'acceptation

- [ ] Diffuser AG-UI par SSE et transporter la carte A2UI versionnée avec contexte, fil, tentative et surface. Valider catalogue React, schéma et droits. Conserver la dernière vue valide en cas d’incompatibilité.
- [ ] La notification de X laisse le focus sur Carrière. Rouvrir sélection, version, brouillon, panneaux, demande et résultat depuis la boîte de réception.
- [ ] Le choix HTTP porte surface, objet et révision. Contrôler à nouveau les droits. Recharger l’état confirmé et ignorer les événements déjà vus après reconnexion.
- [ ] Retrouver la dernière vue valide avec ses éléments épinglés sans inférence. Tester ensemble les versions du SDK et du catalogue de composants.

## Tests automatisés

- Test unitaire : ordre et déduplication des événements.
- Test d’intégration : carte incompatible, droits retirés et réponse perdue.
- Test E2E : fermer dans Carrière, revenir à X, choisir B et observer une décision unique.

## Documentation

- Documenter carte et reprise CTX-01, EVT-01, UI-01, UI-02 et UC-13 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je décide au bon endroit quand je suis disponible.

## Dépendances

- [Story #052](../052/story.md) — Exécuter une comparaison dans un worker isolé.
- [Story #002](../002/story.md) — Changer de projet et reprendre son contexte.

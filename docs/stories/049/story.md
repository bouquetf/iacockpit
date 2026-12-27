# Story #049 : Reprendre les actions existantes dans le modèle de pilotage

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux retrouver mes engagements dans les vues générées afin de poursuivre ma revue.

## Critères d'acceptation

- [ ] Partir d’exemples d’engagements pour faire proposer et vérifier le modèle de pilotage par le parcours conversationnel de #043. Valider la révision avant de reprendre les données. Distinguer une action métier d’une tâche d’agent et conserver le projet comme contexte de travail.

- [ ] Configurer Action et Échéance, Aujourd’hui et En attente avec navigation vers le projet, la dépendance et le dernier résultat. Conserver identifiants, rattachements, historique et liens historiques.
- [ ] Comparer avant bascule les nombres, valeurs et références sur une copie peuplée. Un échec conserve l’ancien parcours. Après réussite, une seule source fait foi et une relance ne duplique rien.
- [ ] Vérifier sur deux projets la revue, la clôture partielle, le report et le regroupement. Le noyau ne dépend pas des noms du modèle personnel.
- [ ] Vérifier UC-02, UC-03 et UC-04 sur les vues générées après migration. La revue affiche le résultat confirmé de chaque décision et les éléments qui restent à reprendre.

## Tests automatisés

- Test unitaire : correspondance des anciens états et liens.
- Test d’intégration : migration répétée et panne avant bascule.
- Test E2E : corriger une proposition issue du dialogue, vérifier que seule la révision approuvée sert à la migration, rejouer les parcours historiques et comparer les vues après recharge.

## Documentation

- Documenter migration, compatibilité et restauration UC-01 à UC-05 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Mes engagements survivent au changement de stockage.

## Dépendances

- [Story #033](../033-done/story.md) — Préserver les actions existantes pendant la transition.
- [Story #044](../044/story.md) — Faire évoluer un modèle peuplé sans perte.
- [Story #048](../048/story.md) — Appliquer des commandes composées à des objets liés.

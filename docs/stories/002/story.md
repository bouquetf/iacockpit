# Story #002 : Consulter et poursuivre la revue du jour

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux consulter mes échéances et avancer dans une revue écrite afin de savoir ce qui est prévu et de décider de la suite.

## Critères d'acceptation

- [ ] La vue Aujourd’hui porte sur la date locale choisie et affiche une ligne par échéance avec lien stable, libellé d’état, créneau, ordre et contexte connu ; un contexte absent est indiqué par un tiret.
- [ ] Les filtres peuvent inclure les éléments terminés selon le choix de l’utilisateur ; les lignes et statuts restent compréhensibles sans couleur.
- [ ] La revue peut avancer à l’élément suivant sur demande ; une demande de contexte ne change pas l’élément courant.
- [ ] Le filtre, la date, l’ordre et l’élément courant sont conservés dans le contexte de revue et peuvent être restaurés après rechargement.
- [ ] Les décisions de revue identifient les échéances visées et montrent séparément les changements confirmés et ceux qui restent à reprendre après un échec.
- [ ] La lecture respecte les droits du projet et passe par la passerelle ; aucune mise à jour non confirmée n’est annoncée.

## Tests automatisés

- Test unitaire : projection d’échéances vers une vue datée, tri et filtres sans perte de précision de créneau.
- Test d’intégration : lecture autorisée et sauvegarde/restauration de l’état de revue.
- Test E2E : ouvrir la vue sur deux projets, avancer puis demander du contexte et vérifier que le curseur reste sur la même ligne.

## Documentation

- Documenter les vues Aujourd’hui et les états de revue.
- Référence : [spécification du cockpit](../../specification/specification.md), « Revue écrite et vues » ; [architecture de référence](../../reference/specification-cockpit-local.md), UC-01 et UC-02.

## Valeur utilisateur

La revue donne une représentation concrète, accessible et reprenable des engagements, au lieu de dépendre d’un échange conversationnel éphémère.

## Dépendances

- Story #001 — projets, actions et échéances identifiables.
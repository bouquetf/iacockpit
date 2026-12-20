# Story #029 : Choisir une prochaine action pour reprendre un projet

**Lot :** Extension après les fondations du lot 2

## Description

En tant qu’utilisateur, je veux retrouver l’état, les blocages et le résultat attendu d’un projet puis choisir une prochaine action afin de reprendre son avancement sans exécution automatique.

## Critères d'acceptation

- [ ] La reprise présente l’état courant, les blocages connus, les résultats attendus et les références autorisées du projet sélectionné.
- [ ] Le cockpit propose au plus une prochaine action réalisable à la fois et indique les éléments qui motivent cette proposition ; l’utilisateur peut la refuser ou demander une autre proposition.
- [ ] Une proposition ne crée ni tâche déléguée, ni écriture, ni envoi externe avant une confirmation distincte de l’utilisateur.
- [ ] La confirmation est rattachée au projet et à sa révision ; si l’état a changé, le système présente à nouveau les informations pertinentes et demande une décision actualisée.
- [ ] Les informations personnelles et professionnelles restent séparées ; la proposition et ses raisons respectent les mêmes droits que les sources utilisées.
- [ ] La décision de l’utilisateur et son résultat confirmé sont journalisés et peuvent être retrouvés après changement de projet.

## Tests automatisés

- Test unitaire : sélection d’une action admissible, proposition unique et refus sans effet métier.
- Test d’intégration : contrôle de révision et de droits avant confirmation.
- Test E2E : reprendre un projet bloqué, examiner une seule proposition, la refuser puis en confirmer une autre sans lancement automatique.

## Documentation

- Documenter les sources prises en compte, la présentation des blocages et la frontière entre proposition, confirmation et exécution.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), pilotage personnel, UC-11.

## Valeur utilisateur

L’utilisateur reprend un projet avec une décision concrète à prendre, tout en gardant la maîtrise de toute action qui modifie l’état.

## Dépendances

- Stories #001, #006 et #008 — projets, reprise de contexte et orchestration/agent disponible.
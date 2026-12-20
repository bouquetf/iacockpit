# Story #008 : Déléguer une comparaison et reprendre son résultat

**Lot :** 2

## Description

En tant qu’utilisateur, je veux demander la comparaison de variantes à un profil d’agent local afin de poursuivre d’autres activités puis décider à partir d’un résultat traçable.

## Critères d'acceptation

- [ ] Je peux sélectionner deux variantes identifiées d’un document et affecter explicitement la tâche au profil de comparaison inscrit au registre ; la découverte ou la préparation seule ne lance pas l’exécution.
- [ ] La tâche conserve les révisions d’entrée, le profil et le skill épinglés, les droits, son identifiant, les tentatives et les livrables dans une file durable.
- [ ] Un worker Quarkus distinct réclame la tâche et utilise la passerelle pour les ressources ; il ne peut joindre directement ni la base métier ni le moteur d’inférence.
- [ ] L’inférence utilise le modèle local préchargé via Docker Model Runner ; si le modèle est indisponible, la tâche reste en attente ou affiche l’indisponibilité, sans repli réseau implicite.
- [ ] La progression AG-UI et la carte A2UI de résultat restent rattachées au bon projet, à la tâche et aux révisions ; le résultat peut être ouvert depuis la notification après changement de projet et redémarrage du client.
- [ ] Une action depuis la carte vérifie de nouveau les droits et la révision, puis n’affiche que l’état confirmé ; une réponse d’issue incertaine est rapprochée avant tout rejeu.
- [ ] Le contexte initial de Carrière ne perd pas le focus lors de l’arrivée d’un résultat sur X.

## Tests automatisés

- Test unitaire : transitions de file, validation du résultat et épinglage des versions d’agent et de skill.
- Test d’intégration : réclamer une tâche, autorisations de passerelle et absence d’accès direct au runner depuis le worker.
- Test E2E : comparer sur X, passer à Carrière, fermer et rouvrir l’UI, puis ouvrir la notification et décider depuis le comparatif.

## Documentation

- Documenter l’affectation, les états de tâche, la configuration du modèle local et les versions A2UI/AG-UI retenues.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), versions 2, GPU-01, CTX-01, EVT-01, UI-02, AGT-01 et SKL-01.

## Valeur utilisateur

Une comparaison peut s’exécuter pendant que l’utilisateur change de projet, et son résultat reste disponible pour une décision ultérieure sans confondre tâche et action enregistrée.

## Dépendances

- Stories #001, #006 et #007 — projets, reprise et persistance.
- La comparaison utilise les documents sélectionnés et leurs révisions ; l’indexation du lot 4 n’est pas un prérequis.
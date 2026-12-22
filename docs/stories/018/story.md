# Story #018 : Déléguer une revue d’architecture via A2A

**Lot :** 8

## Description

En tant qu’utilisateur, je veux confier une révision donnée à un service de revue autonome autorisé afin de retrouver sa question et son rapport après changement de projet ou reconnexion.

## Critères d'acceptation

- [ ] Le profil A2A désigne explicitement un service et une compétence autorisés ; la passerelle vérifie son Agent Card, protocole et authentification avant tout envoi.
- [ ] Avant l’envoi, le cockpit persiste projet, étape, tentative et révision examinée ; seules les données explicitement permises sont transmises.
- [ ] L’adaptateur A2A Java de la passerelle suit durablement l’identifiant de tâche dans PostgreSQL ; les lectures supplémentaires passent par les outils MCP autorisés.
- [ ] Une demande de précision apparaît dans la boîte de réception du bon projet et la réponse depuis sa notification poursuit la même tâche.
- [ ] Après fermeture du cockpit, une reconnexion retrouve l’état et le rapport rattachés au projet, à la tentative et à la révision ; une seule revue et une seule notification de fin sont enregistrées.
- [ ] Si la réponse initiale est perdue, le système tente le rapprochement avec le service ; s’il est impossible, l’état devient « à vérifier » et toute nouvelle soumission automatique est suspendue.
- [ ] Un rapport indique preuves, verdict et remarques ; l’orchestrateur applique les règles du profil sans assimiler le service autonome au worker local du lot 2 ni à ACP.

## Tests automatisés

- Test unitaire : transitions A2A, validation du rapport et déduplication par tentative.
- Test d’intégration : service de revue conteneurisé, persistance de tâche, coupure avant accusé et rapprochement ou état « à vérifier ».
- Test E2E : lancer la revue de X, passer à Carrière, fermer/réouvrir, répondre depuis la notification de X et retrouver un rapport unique.

## Documentation

- Documenter le contrat A2A, le service de pilote, les données transmissibles et la procédure de rapprochement.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 8, A2A-01 et sections « Délégation A2A ».

## Valeur utilisateur

Une revue externe reste rattachée à sa révision et peut attendre une précision sans être perdue ni exécutée en double.

## Dépendances

- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #016](../016/story.md) — Découvrir un outil autorisé par son usage.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.

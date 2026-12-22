# Story #009 : Déclencher une préparation à partir d’un événement

**Lot :** 6

## Description

En tant qu’utilisateur, je veux qu’un événement identifié d’un connecteur autorisé réveille une attente et prépare un brouillon afin de reprendre le travail au bon moment sans doublon.

## Critères d'acceptation

- [ ] Un premier connecteur calendrier ou messagerie, choisi avant son implémentation, expose une règle ciblée par projet, source, condition et profil ; ses identifiants sont fournis au moyen du portefeuille d’accès.
- [ ] La règle vérifie identité durable de l’événement, attente encore ouverte, condition et autorisation avant de créer une exécution.
- [ ] La création de l’exécution et la déduplication par source, événement et règle sont atomiques ; une notification produite par la règle ne relance pas la même chaîne.
- [ ] Un signal ambigu ou partiel laisse l’attente ouverte et demande une clarification ; le résultat préparé est un brouillon, sauf permission explicite autorisant une mise à jour.
- [ ] Après veille ou redémarrage, le connecteur reprend depuis son curseur, déduplique les événements déjà traités et indique une période non couverte si la source ne permet pas le rattrapage.
- [ ] Une réponse distante perdue est vérifiée auprès de la source avant nouvelle tentative ; une issue incertaine suspend seulement les commandes dépendantes de la ressource concernée.
- [ ] La notification ouvre le projet, le message ou rendez-vous source autorisé, la préparation et la décision attendue.
- [ ] Une règle associe signal, conditions du modèle et préparation autorisée. Réutiliser la file et la boîte de réception communes.

## Tests automatisés

- Test unitaire : correspondance de règle, événement ambigu et déduplication.
- Test d’intégration : redémarrage depuis curseur, panne entre action et accusé de réception, absence de double exécution.
- Test E2E : livrer deux fois la même confirmation après veille, ouvrir un seul brouillon puis vérifier qu’un message ambigu maintient l’attente.
- Test de régression : livrer deux fois le même signal après veille puis un signal ambigu et vérifier une seule préparation.

## Documentation

- Documenter le connecteur retenu, ses droits, le contenu des notifications, les limites de rattrapage et les préférences de rappel.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), versions 6, UC-09, UC-10, UC-13, VIE-02 et REC-01.

## Valeur utilisateur

Une attente manuelle peut déclencher une préparation utile sans transformer un signal incertain en décision ni exécuter deux fois le même travail.

## Dépendances

- [Story #023](../023/story.md) — Gérer calendrier, rappels et récurrences locaux.
- [Story #053](../053/story.md) — Revenir à une comparaison depuis sa notification.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.

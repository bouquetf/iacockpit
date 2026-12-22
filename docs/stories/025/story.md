# Story #025 : Déclencher une vérification locale par révision

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur, je veux que le service local détecte mes révisions autorisées pour suivre leur prise en charge sans intervention manuelle.

## Critères d'acceptation

- [ ] Le service peut être installé, démarré et arrêté depuis un clone avec une configuration d’exemple sans secret.
- [ ] Une nouvelle référence autorisée crée une seule tentative visible, identifiée par dépôt, branche et SHA. Une référence non autorisée est rejetée avant exécution.
- [ ] Le redémarrage conserve la file. Une relance manuelle crée une tentative liée, sans masquer la précédente.
- [ ] Le moteur choisi et les limites de détection, durée et concurrence sont justifiés par une mesure reproductible.
- [ ] Le coordinateur et son exécuteur isolé fonctionnent cockpit arrêté. Observer en lecture seule les références locales autorisées sans webhook public. Séparer configuration de confiance et code soumis.

## Tests automatisés

- Test unitaire pour dédupliquer deux événements et refuser une référence inconnue.
- Test d’intégration pour redémarrer entre réception et traitement.
- Test E2E pour créer deux révisions dans un dépôt jetable et suivre les tentatives.
- Test de régression : démarrer sur clone sans cockpit et vérifier qu’une branche non autorisée ne lance aucun code.

## Documentation

Installation, périmètre Git, ressources, choix du moteur et procédure de relance. Voir la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je sais quelle version est en cours de vérification.

## Dépendances

- [Story #001](../001/story.md) — Créer et retrouver projets et actions.

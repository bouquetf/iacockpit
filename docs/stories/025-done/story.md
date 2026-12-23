# Story #025 : Déclencher une vérification locale par révision

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur, je veux retrouver dans Jenkins chaque révision locale autorisée et suivre sa prise en charge même lorsque le cockpit est arrêté.

## Critères d'acceptation

- [ ] Le cluster Jenkins LTS démarre et s’arrête avec son seul projet Docker Compose. Un contrôleur persistant sans exécuteur et deux agents mono-exécuteurs utilisent des réseaux et volumes propres. Seule la boucle locale expose Jenkins. Un clone de confiance et une configuration d’exemple sans secret suffisent pour l’installation.
- [ ] Une nouvelle référence autorisée crée une seule tentative visible, identifiée par dépôt, branche et SHA. Une référence non autorisée est rejetée avant exécution.
- [ ] Le redémarrage conserve la file. Une relance manuelle crée une tentative liée, sans masquer la précédente. Réconcilier une réponse perdue sans seconde admission et montrer le lien vers le build ou son état en attente.
- [ ] Mesurer sur le cluster la détection sous 60 s hors arrêt, une exécution par branche et deux au total, le délai cumulé de 1 800 s et son respect après interruption, y compris si un agent survit.
- [ ] L’adaptateur observe Git en lecture seule et soumet à Jenkins sans webhook public. Après acquittement de stop, l’observateur en cours de démarrage ne peut plus soumettre de nouvelle demande. Les demandes déjà envoyées restent sous le contrôle de Jenkins. Le pipeline versionné de confiance reste indépendant du code soumis.

## Tests automatisés

- Recréer le cluster isolé avec une tentative en attente, déconnecter un agent et vérifier l’historique, les plafonds et l’absence de dépendance au cockpit.
- Test unitaire pour dédupliquer deux événements et refuser une référence inconnue.
- Test d’intégration pour redémarrer entre réception et traitement.
- Test E2E pour créer deux révisions dans un dépôt jetable et suivre les tentatives.
- Test de régression : démarrer sur clone sans cockpit et vérifier qu’une branche non autorisée ne lance aucun code.

## Documentation

[Installation et arrêt du cluster](../../../ci/README.md), migration du prototype, périmètre Git, ressources et relance. Voir la [spécification CI/CD](../../specification/ci-cd-locale.md) et la [décision Jenkins](../../architecture/adr-002-jenkins-local.md).

## Valeur utilisateur

Je sais quelle version est en cours de vérification.

## Dépendances

- [Story #001](../001-done/story.md) — Créer et retrouver projets et actions.

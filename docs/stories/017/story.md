# Story #017 : Changer de harnais en conservant le dossier de transfert

**Lot :** 8

## Description

En tant qu’utilisateur, je veux remettre un dossier de transfert versionné à un second harnais afin de poursuivre une étape sans perdre les entrées, décisions et résultats déjà établis.

## Critères d'acceptation

- [ ] Le contrat de transfert référence objectif, identifiants d’étape et tentative, sources/révisions autorisées, livrables, décisions, questions ouvertes et vérifications accomplies.
- [ ] Le dossier est matérialisé dans le même espace alloué et autorisé ; le second harnais ne reçoit ni secret non requis ni ressource d’un autre projet.
- [ ] Le changement de harnais est enregistré avec son identité/version et ne change pas la révision de référence sans validation explicite.
- [ ] Avant transfert du droit d’écriture, le premier harnais est arrêté ou suspendu et les changements utiles sont enregistrés dans un commit ou un point de reprise explicite.
- [ ] Si l’état d’écriture est indéterminé, le cockpit conserve le dossier, bloque le relais concurrent et demande une vérification ; les autres ressources indépendantes restent utilisables.
- [ ] Le second harnais peut reprendre et remettre un résultat qui conserve le lien aux entrées et à la version initiale.
- [ ] Pour Codex, distinguer le client appelant un outil MCP local du pilotage CLI par un adaptateur isolé. Contrôler les chemins accessibles dans les deux sens.

## Tests automatisés

- Test unitaire : validation du manifeste de transfert et absence d’identifiants sensibles.
- Test d’intégration : écrire avec un premier harnais, transférer puis reprendre avec un adaptateur différent dans le même dossier.
- Test E2E : exécuter deux étapes successives avec deux harnais et vérifier les révisions et résultats dans le suivi.
- Test de régression : interrompre le harnais et transférer les fichiers autorisés au second sans partager de secret.

## Documentation

- Documenter le format du dossier de transfert et les capacités déclarées par chaque adaptateur.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), AGT-01, DEV-01 et version 8.

## Valeur utilisateur

Le remplacement d’un moteur ou d’un harnais ne fait pas perdre la continuité métier du travail.

## Dépendances

- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #011](../011/story.md) — Isoler les tâches Git et ouvrir leur worktree.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.

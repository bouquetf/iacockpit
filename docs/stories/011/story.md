# Story #011 : Isoler les tâches Git et ouvrir leur worktree

**Lot :** 7

## Description

En tant qu’utilisateur, je veux attribuer un espace de travail isolé à chaque tâche et l’ouvrir dans mon IDE afin d’examiner les modifications sans exposer les autres worktrees.

## Critères d'acceptation

- [ ] L’adaptateur Git crée une branche et un worktree par tâche concurrente depuis un commit de référence identifié ; les métadonnées Git partagées sont manipulées uniquement par l’adaptateur mandaté.
- [ ] Chaque exécuteur reçoit uniquement le dossier alloué ; les worktrees persistent après remplacement ou redémarrage du conteneur.
- [ ] Le cockpit affiche l’identifiant du worktree, la branche, le commit de référence, l’agent, l’étape et les changements visibles.
- [ ] L’ouverture dans l’IDE résout le chemin hôte à partir de l’identifiant logique ; le chemin hôte/conteneur et l’accès en écriture sont documentés.
- [ ] L’observation peut se faire en lecture seule ou sur instantané ; le transfert du droit d’écriture attend l’arrêt effectif des écritures de l’agent.
- [ ] Un conflit ou état Git indéterminé suspend le relais et conserve le dossier pour inspection ; aucun travail utile n’est supprimé lors d’une reprise.
- [ ] Les opérations de lecture ou publication via une autre façade appliquent les mêmes droits et arbitrages de concurrence.
- [ ] Lors du remplacement d’un exécuteur, préserver aussi les fichiers nouveaux non commités. Un espace voisin reste inaccessible.
- [ ] Interrompre le worker après ouverture native et avant accusé de réception. Rapprocher l’effet avant toute relance (REC-01).

- [ ] Pour IA Cockpit, réutiliser la préparation de [#058](../058-done/story.md) lorsqu’elle est disponible. Respecter les réglages versionnés propres à chaque dépôt et signaler les prérequis IDE manquants sans copier le profil personnel.

## Tests automatisés

- Ouvrir deux worktrees de profils distincts et vérifier le SDK, le profil actif et l’absence de transfert de réglages privés.

- Test unitaire : résolution d’identifiant worktree et des chemins hôte/conteneur.
- Test d’intégration : deux worktrees isolés, reprise d’un dossier après redémarrage et refus d’accès à un worktree voisin.
- Test E2E : ouvrir la branche voulue dans l’IDE, écrire un fichier non commité, redémarrer l’exécuteur et retrouver le fichier.
- Test de régression : ouvrir le même fichier depuis le poste après remplacement et tenter l’accès à l’autre branche.

## Documentation

- Documenter l’allocation, l’ouverture native, le transfert du contrôle et les limites des montages en lecture seule.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), DEV-01 et DEV-03.

## Valeur utilisateur

Les tâches parallèles ne se mélangent pas et restent accessibles depuis le poste après une panne d’exécution.

## Dépendances

- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #003](../003/story.md) — Préserver et restaurer les données locales.

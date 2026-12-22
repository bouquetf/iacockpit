# Story #013 : Piloter une session de développement via ACP si compatible

**Lot :** 7 — option à évaluer

## Description

En tant qu’utilisateur, je veux observer et interrompre depuis le cockpit une session de développement compatible afin de garder le contrôle du worktree et de sa reprise.

## Critères d'acceptation

- [ ] L’intégration n’est activée que pour un couple client/agent identifié dont les rôles, capacités, version et conditions de lancement ont été vérifiés ; sinon le parcours Git et dossier de transfert reste utilisable sans ACP.
- [ ] Le worker négocie le protocole et les capacités, crée la session dans le worktree alloué et associe l’identifiant de session à la tentative métier.
- [ ] Progression, demandes de permission et résultats sont visibles ; les permissions sont arbitrées par la politique du projet et ne donnent pas accès à des fichiers ou outils hors capacités accordées.
- [ ] Une annulation demandée, la fin effective du tour et la validation de l’étape restent des états distincts ; le transfert d’écriture attend l’arrêt des écritures.
- [ ] À la perte de session, les fichiers et le dernier point de reprise restent présents ; la reprise utilise une capacité compatible ou le dossier de transfert, sans prétendre restaurer un dialogue non supporté.
- [ ] Les événements du cockpit identifient le worktree, la tentative et le résultat confirmé.

## Tests automatisés

- Test unitaire : traduction d’événements ACP et transitions annulation/fin/validation.
- Test d’intégration : session compatible dans le worktree, permission refusée hors politique et perte de session.
- Test E2E : observer une modification depuis l’IDE et le cockpit, demander l’annulation, attendre l’arrêt et vérifier la reprise des fichiers.

## Documentation

- Documenter le couple/version vérifiés, capacités non prises en charge et mode de reprise de repli.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), section « Option ACP » et ACP-01.

## Valeur utilisateur

Le pilotage intégré est testé et contrôlable sans rendre ACP obligatoire ni confondre l’agent de code avec un worker applicatif ou un service A2A.

## Dépendances

- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #011](../011/story.md) — Isoler les tâches Git et ouvrir leur worktree.

# Story #004 : Continuer une revue entre la voix et l’écran

**Lot :** 3

## Description

En tant qu’utilisateur, je veux dicter une commande puis poursuivre ou corriger par écrit afin d’utiliser les mêmes actions et échéances sur les deux canaux.

## Critères d'acceptation

- [ ] Le navigateur peut capturer une demande vocale, la faire transcrire localement et restituer une réponse vocale locale ; les commandes portent les mêmes identifiants métier et contrôles que l’interface écrite.
- [ ] Une demande de contexte, une interruption ou une demande de répétition conserve l’échéance courante et ne fait pas avancer le curseur.
- [ ] Une correction écrite après la voix vise l’action et l’occurrence existantes, ne crée pas de doublon et affiche le résultat effectivement confirmé.
- [ ] Après préchargement des modèles, le scénario défini fonctionne sans accès Internet et ne tente pas de repli vers un fournisseur distant.
- [ ] Si la transcription, la synthèse ou le modèle local est indisponible, le cockpit l’indique et laisse possible la poursuite écrite ; l’action métier n’est pas déclarée exécutée.
- [ ] Les réponses orales n’incluent que les informations permises par le contexte et les droits en vigueur.
- [ ] Le service FastAPI reçoit le flux WebSocket et utilise faster-whisper et Piper locaux. Réutiliser les commandes du modèle publié et demander une précision si la cible est ambiguë.

## Tests automatisés

- Test unitaire : conservation du curseur pendant interruption et liaison d’une correction au même identifiant.
- Test d’intégration : traitement local d’une commande vocale par la passerelle et vérification de l’absence de sortie réseau non autorisée.
- Test E2E : dicter un report, interrompre la revue puis corriger le même élément au clavier.
- Test de régression : interrompre une dictée de deux reports, revenir à la même ligne et corriger une seule cible.

## Documentation

- Décrire préparation des modèles, permissions micro et comportements en cas d’interruption ou d’indisponibilité.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 3, VOX-01 et LOCAL-01.

## Valeur utilisateur

La revue peut se poursuivre naturellement lorsque l’utilisateur change de canal, sans divergence entre ce qu’il dit et ce qui est enregistré.

## Dépendances

- [Story #053](../053/story.md) — Revenir à une comparaison depuis sa notification.
- [Story #049](../049/story.md) — Reprendre les actions existantes dans le modèle de pilotage.

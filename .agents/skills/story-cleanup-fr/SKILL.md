---
name: story-cleanup-fr
description: Contrôler GitHub et nettoyer les ressources de la story après chaque clôture intégrée.
---

# Nettoyage après clôture

Le parent pilote cette étape depuis un espace distinct. La rejouer sans effet sur les ressources déjà retirées. En cas de doute, conserver la ressource et consigner le motif et la prochaine action.

## Vérifier GitHub avant tout retrait

1. Faire contrôler en lecture seule par story_workspace le dépôt, les PR de livraison et de clôture fusionnées vers master, leurs têtes et commits intégrés, la présence de docs/stories/NNN-done sur la cible et les preuves conservées. Relever les PR encore ouvertes qui utilisent ces branches comme source ou cible.
2. Exécuter `git fetch origin master`, puis comparer `git rev-parse origin/master` avec `git ls-remote --exit-code origin refs/heads/master`. Exiger un dépôt complet (`git rev-parse --is-shallow-repository` retourne false). Sur le SHA distant vérifié, exiger le succès de `git --no-replace-objects merge-base --is-ancestor <commit-intégré> <sha-distant>` pour les deux intégrations et de `git --no-replace-objects rev-list --merges -1 <sha-distant>` avec sortie vide.
3. En cas de divergence, fusion non linéaire, accès incomplet ou échec de commande, suspendre le nettoyage. Rapporter les SHA concernés sans réécriture, publication forcée ni correction automatique de master.

## Retirer uniquement les ressources devenues inutiles

- Inventorier `git worktree list --porcelain`, `git branch -vv` et `git ls-remote --heads origin`. Rapprocher les chemins et SHA du registre de la story, y compris les espaces de validation, d'intégration et de clôture. Un nom similaire ne prouve aucune appartenance. Exclure les branches partagées, protégées, actives ou utilisées par une autre PR, les espaces principaux, verrouillés ou utilisés par un processus et tout travail postérieur à la tête validée.
- Recontrôler juste avant retrait le chemin absolu, la branche et HEAD, puis `git -C <chemin> status --porcelain --untracked-files=all --ignored`. Conserver tout espace modifié ou contenant des fichiers non suivis, preuves uniques ou données ignorées à préserver. Après vérification des fichiers ignorés jetables, retirer seulement un espace dédié propre avec `git worktree remove <chemin>`, sans force. Préserver les volumes et les données persistantes.
- Depuis un espace propre sur la cible vérifiée, exiger que la pointe locale soit ancêtre de la cible et absente des autres worktrees avant `git branch -d -- <branche>`. Si la suppression sûre échoue ou si un squash ou rebase empêche de prouver cette ascendance, conserver la branche pour revue. Ne jamais utiliser -D ni de purge globale.
- Pour une branche GitHub dédiée encore présente, vérifier à nouveau son SHA contre la tête de PR fusionnée. Demander un accord explicite de suppression distante si absent. Utiliser uniquement un retrait conditionné au SHA vérifié, sans écrasement forcé. Si cette garantie manque, conserver la branche.

## Restituer

Répéter les inventaires et la vérification de linéarité sur la cible GitHub actualisée. Rapporter PR, SHA, ressources retirées, absentes ou conservées et motifs. En cas de changement concurrent, réévaluer avant de poursuivre. Ne pas créer de nouvelle PR de clôture pour ce bilan.

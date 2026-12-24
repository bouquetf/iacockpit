---
name: story-cleanup-fr
description: Contrôler GitHub et nettoyer les ressources de la story après chaque PR intégrée dans master.
---

# Nettoyage après intégration

Le parent pilote cette étape depuis un espace distinct. La rejouer sans effet sur les ressources déjà retirées. En cas de doute, conserver la ressource et consigner le motif et la prochaine action.

## Vérifier GitHub avant tout retrait

1. Faire contrôler en lecture seule par story_workspace le dépôt, chaque PR fusionnée vers master, sa cible avant fusion, sa tête, le dernier commit intégré et les preuves conservées. Pour une clôture, vérifier aussi la livraison et docs/stories/NNN-done. Pour une livraison, préparer d’abord la clôture et conserver tout ce dont elle dépend. Un correctif ultérieur suit ce même nettoyage sans rouvrir la story. Relever les PR encore ouvertes qui utilisent ces branches comme source ou cible.
2. Exécuter `git fetch origin master`, puis comparer `git rev-parse origin/master` avec `git ls-remote --exit-code origin refs/heads/master`. Exiger un dépôt complet (`git rev-parse --is-shallow-repository` retourne false). Sur le SHA distant vérifié, exiger le succès de `git --no-replace-objects merge-base --is-ancestor <commit-intégré> <sha-distant>` pour chaque intégration concernée et de `git --no-replace-objects rev-list --merges -1 <sha-distant>` avec sortie vide.
3. En cas de divergence, fusion non linéaire, accès incomplet ou échec de commande, suspendre le nettoyage. Rapporter les SHA concernés sans réécriture, publication forcée ni correction automatique de master.

## Retirer uniquement les ressources devenues inutiles

- Inventorier `git worktree list --porcelain`, `git branch -vv` et `git ls-remote --heads origin`. Rapprocher les chemins et SHA du registre de la story, y compris les espaces de validation, d'intégration et de clôture. Un nom similaire ne prouve aucune appartenance. Exclure les branches partagées, protégées, actives ou utilisées par une autre PR, les espaces principaux, verrouillés ou utilisés par un processus et tout travail postérieur à la tête validée.
- Recontrôler juste avant retrait le chemin absolu, la branche et HEAD, puis `git -C <chemin> status --porcelain --untracked-files=all --ignored`. Conserver tout espace modifié ou contenant des fichiers non suivis, preuves uniques ou données ignorées à préserver. Après vérification des fichiers ignorés jetables, retirer seulement un espace dédié propre avec `git worktree remove <chemin>`, sans force. Préserver les volumes et les données persistantes.
## Reconnaître les branches intégrées

Pour chaque PR, retrouver aussi les branches sources remplacées par une branche de préparation, les reprises et les branches de correctif. Utiliser les SHA consignés avant le rejeu et la fusion. Comparer à la plage historique de la PR, même si master a avancé depuis. Une branche partiellement reprise, une résolution de conflit différente ou une preuve ambiguë impose une revue. Ne pas déduire une intégration du nom, du statut de suivi ou du seul patch-id.

1. Identifier la référence complète, sa pointe enregistrée, le SHA de master juste avant la fusion, le dernier commit intégré de la PR et le SHA actuel vérifié de master. Exiger que la pointe soit inchangée. Actualiser séparément la référence distante de suivi si nécessaire. Une branche absente ne doit pas être recréée.
2. Pour une pointe ancêtre de la cible, utiliser la preuve d’ascendance. Sinon, exécuter depuis la racine de confiance `python -B tools/verify_integration.py <ref> <pointe> <avant> <intégré> <cible>` pour chaque référence locale ou de suivi distante. Le code 0 confirme que les chemins, modes et objets avant et après sont identiques entre le changement cumulé de la branche et celui de la PR. Le contrôle fonctionne pour plusieurs commits regroupés et pour une source rejouée sur une base différente. Il ne vérifie ni le mandat ni les PR ouvertes.
3. Recontrôler les protections, les PR ouvertes, les autres utilisateurs, les worktrees et les SHA juste avant chaque retrait. Refuser toute référence symbolique. Archiver les preuves utiles hors des espaces retirés. Conserver toute branche avec du travail unique, y compris une reprise partielle ou des commits postérieurs à la pointe enregistrée.

## Retirer les références vérifiées

- Traiter chaque branche distante dédiée avec accord explicite. Pour la tête de PR, exiger le SHA fusionné côté source. Pour une source intermédiaire, exiger sa pointe enregistrée et sa propre preuve. Contrôler `git ls-remote --heads origin refs/heads/<branche>` et utiliser uniquement `git push --force-with-lease=refs/heads/<branche>:<pointe> origin :refs/heads/<branche>`. Le bail conditionne uniquement la suppression de cette référence au SHA prévu. Ne jamais forcer une mise à jour ni retirer une branche partagée. Si le bail échoue, suspendre et refaire l’inventaire.
- Pour chaque branche locale dédiée, vérifier de nouveau son absence de tous les worktrees. Après preuve, utiliser `git update-ref --no-deref -d refs/heads/<branche> <pointe>` pour conditionner la suppression à la pointe vérifiée, même après rebase ou squash. Contrôler l’absence de la référence et retirer uniquement sa section locale `branch.<branche>` si elle ne contient que le suivi devenu obsolète. Conserver et signaler toute configuration personnalisée. Ne jamais utiliser `git branch -D` ni de purge globale.
- Vérifier l’absence de la branche distante et de sa référence de suivi. Si seule la référence de suivi persiste au SHA attendu, la retirer avec le même contrôle de pointe sous `refs/remotes/origin/`. Une disparition déjà confirmée est un succès.

## Restituer

Répéter les inventaires et la vérification de linéarité sur la cible GitHub actualisée. Rapporter PR, SHA, ressources retirées, absentes ou conservées et motifs. En cas de changement concurrent, réévaluer avant de poursuivre. Ne pas créer de nouvelle PR de clôture pour ce bilan.

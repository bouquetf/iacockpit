---
name: story-delivery-fr
description: Préparer les preuves et une proposition de PR après validation sans lancer de mise en production.
---

# Revue avant PR

Appliquer la [politique d’historique linéaire](../../../docs/guides/workflow.md#historique-linéaire) pour toute intégration, y compris les clôtures. Sur une branche divergente, rejouer les commits propres à la story sur la cible actualisée dans une branche de préparation si nécessaire. Revalider le candidat. Exiger une avance rapide locale et zéro commit de fusion dans la plage introduite. Ne jamais réécrire une branche publiée.

Vérifier le dernier résultat et le bilan de la story. Exiger un GO compatible avec les tâches restantes et [story-docs](../story-docs/SKILL.md) pour les changements visibles. Charger story_release et qa_trace. Rapprocher base, diff et SHA testé. Si des fichiers ont changé, invalider et rejouer les contrôles affectés. Consolider critère, scénario, test, résultat, version, guide et réserves dans la proposition de PR. Distinguer preuves locales sur arbre modifié et preuves du commit exact sur clone propre. Ne pas inclure de chemins personnels ni de secrets.

Vérifier la politique du plan et les preuves par outil selon la [grille](../validation-workflow-fr/references/qualite.md). Sans version, maintenir la règle stricte. Sous `errors-v1` (ajouter `--policy errors-v1`) ou `regressions-v1`, rejouer la comparaison pour le candidat combiné propre avec `--combined --target <SHA-cible-avant-intégration>`. Exiger le code 0 et les autres contrôles obligatoires. Suspendre toute livraison sur preuve obligatoire manquante ou régression bloquante.

Appliquer [commit-message](../commit-message/SKILL.md). Proposer des lots ciblés. Ne faire de commit, push ou ouverture de PR que sur demande correspondante, puis contrôler le SHA réellement publié. Revalider le résultat combiné avant fusion. L’approbation humaine, l’exploitation et la production restent hors du workflow automatique.

## Arrêt obligatoire après Jenkins

Créer une PR distincte par story. Indiquer clairement son numéro cible dans le titre, par exemple `[#031] Sécuriser les mutations de la passerelle`. Vérifier cette correspondance avant la fusion. Après commit et push, appliquer la [validation Jenkins avant fusion](../../../docs/guides/workflow.md#validation-jenkins-avant-fusion). Vérifier le SHA distant, suivre le build de confiance jusqu’au résultat terminal et rapprocher SUCCESS, PASS et le SHA testé. Refuser toute preuve partielle ou limitée aux métadonnées. Présenter le résultat avec la PR et les réserves. Consigner les branches sources avant tout rejeu, leurs pointes, la branche publiée et la cible avant fusion. Demander alors l’accord explicite pour ce SHA et, séparément dans la même demande, le retrait après intégration des branches distantes dédiées nommées. Arrêter. Un accord de fusion seul ne vaut pas autorisation de suppression distante. Interdire toute fusion automatique ou fondée sur un accord antérieur au résultat. Revérifier la tête et la cible avant fusion et reprendre la validation et la demande d’accord en cas de changement. Cette règle couvre également la PR de clôture.

## Après intégration dans master

Pour chaque story livrée, confirmer la PR fusionnée vers `master`, son contenu et le dernier verdict. Un GO seul, une PR de préparation ou une fusion vers une branche intermédiaire ne clôturent rien. Après `git fetch origin master`, utiliser un worktree propre sur `origin/master` pour la clôture. Lancer `python -B tools/complete_stories.py NNN` avant tout nettoyage, même si les worktrees sont conservés. Le script contrôle le dernier cycle et les tâches, renomme le dossier et corrige les liens Markdown relatifs. Si des réserves subsistent, confirmer qu’elles sont toutes facultatives et les conserver dans le bilan.

Actualiser les vagues et le graphe du [plan](../../../docs/stories/plan-implementation.md), garder la fiche dans le catalogue et vérifier les liens. Exécuter `python -B tools/workflow.py`. Préserver les preuves historiques et les identifiants numériques. Soumettre le changement de clôture via une PR distincte selon le mandat de publication, exclusivement par Rebase and merge ou Squash and merge. Vérifier le chemin sur master. Une PR de clôture ne déclenche pas une autre clôture.

Après chaque fusion dans master, y compris une reprise, un correctif sur une story archivée et la clôture, exécuter systématiquement [story-cleanup-fr](../story-cleanup-fr/SKILL.md). Vérifier la linéarité sur GitHub, traiter les worktrees et branches de la story puis restituer les éléments conservés et les blocages éventuels.

## Revue parallèle et décision

En cas d’attestation manquante, suivre la [remise indépendante et la clôture humaine](../../../docs/guides/attestation-independante.md). Publier le rapport bloqué et poser la question immédiatement. Après vérification du reçu par le canal distinct et de la promotion en lecture seule, demander à l’humain de finaliser la revue. Vérifier la présence de chaque question dans le dashboard avant de terminer le tour. Une réponse de clôture ne vaut pas accord de fusion.

À chaque résultat terminal, appliquer la [revue parallèle après Jenkins](../../../docs/guides/workflow.md#revue-parallèle-après-jenkins). Inviter immédiatement à la lecture humaine pendant le lancement des contrôles autorisés. Relier la revue et son rapport à la tentative CI. Rapprocher les preuves en cas de reprise, sans rejouer un travail déjà terminé. Présenter les constats et les choix possibles avant de solliciter une réponse. Une promotion bloquée interdit de proposer la fusion.

## Déploiement après fusion

Dès confirmation de chaque fusion, avant retrait des espaces, préserver hors worktree le dossier de promotion et son paquet. Mandater `iaflow_deployer` selon [iaflow-deploy](../iaflow-deploy/SKILL.md) et le [guide local](../../../docs/guides/deploiement-local.md). L’accord de fusion ne couvre pas le déploiement. Continuer clôture et nettoyage même si la mise en service attend une décision. Si master avance, reprendre la vérification sur sa nouvelle pointe. Restituer séparément le SHA réellement en service, les preuves et les éventuels blocages.

---
name: story-cleanup-fr
description: Vérifier et retirer sur demande un worktree de story déjà fusionnée.
---

# Après fusion

Depuis un autre worktree, faire contrôler par story_workspace la racine exacte, l’identifiant de PR fusionnée et son SHA, les éventuels commits ultérieurs, les fichiers non suivis, ignorés à conserver et les preuves locales. Si fusion ou conservation incertaine, arrêter. Proposer le nettoyage des seules ressources étiquetées pour la story. Après demande explicite et vérification, exécuter git worktree remove sur ce chemin précis, sans force. Contrôler git worktree list. Ne supprimer ni branche distante ni volume persistant ni artefact d’un autre projet.

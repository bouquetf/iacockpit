# Proposition de conception à vérifier sur la base 9664d2d

## Préparer puis contrôler

Inventorier les réglages versionnés à appliquer dans un nouveau worktree. Vérifier les installations séparément et signaler toute divergence sans écraser les réglages locaux. Réserver une commande locale au précontrôle. Qualifier Qodana avec le profil du dépôt avant toute activation. Fournir une analyse IntelliJ complémentaire quand la correspondance est incomplète.

Le mode actuel de tools/diagnostics.py lit la copie de travail. Pour le précommit, matérialiser dans un répertoire temporaire l’arbre de l’index, sans stash, ajout, changement de branche ou modification de HEAD. Comparer à HEAD et vérifier que l’index et HEAD sont inchangés à la fin. Maintenir le contrôle story sur la cible. Prévoir un retour au contrôle manuel documenté et préserver les hooks existants. Ne jamais installer un hook global.

## Contrat commun propos?

Utiliser le [contrat de preuve](../../../contrat-preuves.md) et tester le m?me exemple complet puis tronqu?. Conserver les tests ind?pendants de la branche voisine.

# Story 087 · Cycle 001 · GO avec réserves

Le 2 janvier 2027 sur la branche story/087-reusable-issuer, base 4406f0e. b87 a relu le résultat vers 14 h 32, en moins d’une minute. Les deux tâches sont terminées. L’identité mTLS a été préparée sur le poste, puis vérifiée sans changement. Le serveur a été lancé, réutilisé et arrêté sur un banc synthétique distinct.

L’[audit](../../validation/20270102-142945-4406f0e/index.md) confirme neuf tests de préparation, seize du service et 37 contrôles supplémentaires. Les décisions révoquées restent refusées après redémarrage. Le parcours lent a été testé avec le client corrigé de la PR #106. Voir le [guide](../../../../functional/087.md) et le [journal des modifications](../../../../../CHANGELOG.md).

Le feu vert concerne le comportement local. Les droits administratifs réels, le fonctionnement Linux et l’arrêt brutal restent à qualifier. Pour utiliser le service en exploitation, l’autorité indépendante doit qualifier et habiliter l’installation. Le coordinateur reprendra alors le contrôle de disponibilité sans recréer les certificats. Aucun droit opérationnel ni accord de fusion obtenu dans ce cycle.

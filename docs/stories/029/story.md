# Story #029 : Reprendre et nettoyer les essais de CI/CD locale

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que mainteneur, je veux maîtriser les ressources du service et retrouver les résultats après un incident.

## Critères d'acceptation

- [ ] Recréer le contrôleur Jenkins avec son volume puis remplacer un agent sans affecter l’application. Réconcilier file, builds, échéances et déploiements par tentative. Vérifier que les purges sont bornées au projet visé.
- [ ] Le service reconstitue les états après interruption et signale les tentatives incomplètes sans les déclarer réussies.
- [ ] Les plafonds de durée, de concurrence et de stockage sont vérifiés. Une tentative bloquée est arrêtée et sa cause est consultable.
- [ ] L’expiration ou le nettoyage d’une branche ne touche ni les autres instances, ni les données utilisateur. Les synthèses restent disponibles pendant la période configurée.
- [ ] Un essai complet depuis une copie propre documente le démarrage, la détection, la validation, le déploiement, la panne et la reprise.
- [ ] Sur deux branches parallèles, restaurer la file après arrêt, distinguer tentatives anciennes et récentes et libérer uniquement les ports, volumes et bases du périmètre expiré.
- [ ] Après arrêt brutal du moteur Docker, marquer le nettoyage en attente. À son retour, rapprocher les identifiants du projet, de la branche et de la tentative avec les ressources réelles. Supprimer uniquement les ressources orphelines attribuées avec certitude. Préserver les preuves, ressources partagées et essais actifs. Borner les reprises, exposer les échecs partiels et permettre un rejeu sans effet supplémentaire.

- [ ] Attribuer dès la création un propriétaire, une tentative et une échéance aux piles de qualification et aux ressources temporaires de build. À la fin, même sur échec ou annulation, exporter les preuves puis retirer automatiquement les ressources temporaires attribuées. Après interruption, reprendre au redémarrage. Suspendre et signaler tout retrait ambigu ou dont l'export échoue. Exclure le cluster permanent et les piles historiques traitées par [#071](../071-done/story.md).
- [ ] Appliquer séparément les valeurs par défaut de 24 h d'inactivité pour TEST et de 14 jours pour les synthèses. Tracer les changements. Vérifier les inventaires et la relecture hors ligne des diagnostics expurgés.

## Tests automatisés

- Créer puis interrompre une qualification jetable. Simuler un export impossible, rétablir le stockage et rejouer le nettoyage deux fois. Comparer les inventaires après succès, échec et annulation avec un cluster permanent et une TEST active comme témoins.

- Test de régression : placer des témoins hors du périmètre TEST pour simuler l’instance personnelle et ses sauvegardes. Vérifier leur intégrité après reprise, expiration et purge de deux branches.

- Interrompre un moteur Docker jetable en cours de build puis de purge. Simuler une panne prolongée et deux reprises. Vérifier réseaux, volumes, conteneurs et ports, y compris une ressource sans propriétaire et une branche voisine.

- Simuler perte de réponse après admission, perte d’agent à échéance et arrêt concurrent au démarrage. Contrôler absence de doublon et de suppression croisée.
- Test unitaire pour tester les bornes d’expiration avec une horloge simulée.
- Test d’intégration pour interrompre le service pendant un essai et vérifier la reprise.
- Test E2E pour nettoyer une branche expirée pendant qu’une autre reste consultable.
- Test de régression : simuler concurrence, quota dépassé, révision obsolète, test rouge et échec de santé en préservant les données du développeur.

## Documentation

Exploitation du seul service CI, quotas, purge, diagnostic et reprise. Voir la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux laisser fonctionner la CI locale sans accumuler de ressources orphelines.

## Dépendances

- [Story #028](../028-done/story.md) — Déployer automatiquement le livrable validé en test.

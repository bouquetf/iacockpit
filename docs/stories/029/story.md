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

## Tests automatisés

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

- [Story #028](../028/story.md) — Déployer automatiquement le livrable validé en test.

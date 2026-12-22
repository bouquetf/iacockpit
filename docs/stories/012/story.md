# Story #012 : Intégrer et publier un binaire vérifié

**Lot :** 7

## Description

En tant qu’utilisateur, je veux intégrer les modifications, exécuter les vérifications sur la révision combinée et publier le binaire correspondant afin de savoir exactement ce que je peux exécuter.

## Critères d'acceptation

- [ ] L’intégration est réalisée sur un espace dédié et enregistre le commit combiné ; les tests et la compilation s’exécutent sur cette révision exacte.
- [ ] Un conflit Git ou un échec de vérification suspend la publication, présente les éléments concernés et permet une correction puis une nouvelle vérification.
- [ ] La commande, dépendances, chaîne d’outils, OS et architecture cibles proviennent d’un profil explicite ; une cible incompatible avec le worker est refusée ou transmise à un exécuteur autorisé.
- [ ] Un binaire n’est publié qu’après réussite des vérifications requises ; il est accompagné de la cible, du commit, du rapport et d’une empreinte d’intégrité.
- [ ] L’utilisateur peut télécharger le livrable et retrouver l’historique des versions ; la rétention ne supprime pas un livrable référencé par une étape active.
- [ ] Le parcours ne dépend pas d’une sortie réseau implicite ; les dépendances hors ligne nécessaires sont préparées et leur indisponibilité est visible.
- [ ] Une preuve de CI locale ne vaut que pour la révision intégrée et les règles correspondantes. Le déploiement de test ne publie aucun binaire utilisateur.

## Tests automatisés

- Test unitaire : décision d’éligibilité à la publication selon commit, cible et état des vérifications.
- Test d’intégration : conflit, échec puis reprise sur commit intégré avec empreinte conservée.
- Test E2E : provoquer un conflit, le résoudre, relancer les tests, télécharger le binaire et l’exécuter sur la cible annoncée.
- Test de régression : rejeter un rapport vert portant sur un seul parent et bloquer la publication après échec du candidat.

## Documentation

- Documenter la chaîne de build, les cibles prises en charge, les résultats vérifiés et l’historique des livrables.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 7 et DEV-02.

## Valeur utilisateur

Le livrable téléchargé est relié à une révision intégrée et à des tests observables, pas seulement à un état de branche supposé.

## Dépendances

- [Story #011](../011/story.md) — Isoler les tâches Git et ouvrir leur worktree.
- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #003](../003/story.md) — Préserver et restaurer les données locales.

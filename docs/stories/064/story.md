# Story #064 : Sauvegarder et restaurer le socle de données

**Lot :** 1 - Première utilisation personnelle

## Description

En tant qu’utilisateur du cockpit local, je veux vérifier que je peux récupérer mes premières données avant de les confier à une nouvelle version.

## Critères d’acceptation

- [ ] Depuis le poste, produire une sauvegarde cohérente de PostgreSQL et des fichiers persistants de la version installée. Identifier date, version applicative, schéma, contenu, exclusions et empreintes. Empêcher les écritures concurrentes de désynchroniser les fichiers et la base.
- [ ] Conserver la sauvegarde hors des volumes applicatifs, de Jenkins et des essais de branche, avec accès limité à l’utilisateur. Le nettoyage de TEST ne peut ni la lire ni la supprimer.
- [ ] Restaurer dans une instance locale vierge et isolée, sans toucher à la source. Vérifier les identifiants, états, historiques et liens d’une action partagée entre deux projets, puis la disponibilité après redémarrage.
- [ ] Signaler toute interruption, incompatibilité, pièce manquante ou altération. Seule une restauration contrôlée rend la sauvegarde utilisable pour une mise à jour. Conserver la dernière sauvegarde vérifiée en cas d’échec.
- [ ] Déclarer les données persistantes couvertes à chaque nouvelle version. Une donnée sans procédure de récupération bloque la mise à jour personnelle. La [story #003](../003/story.md) étendra la recette au modèle complet.

## Tests automatisés

- Test unitaire : détecter une empreinte incorrecte, un fichier absent et un schéma incompatible.
- Test d’intégration : sauvegarder pendant une tentative d’écriture, restaurer sur PostgreSQL vierge et comparer les références et fichiers à la source.
- Test E2E : avec des données synthétiques, interrompre une sauvegarde, nettoyer un essai de branche et récupérer les deux projets depuis la dernière copie vérifiée.

## Documentation

- Décrire la création, la vérification, les limites et la reprise sur un poste vierge dans le guide de la story. Préciser où conserver la copie à l’écart des ressources de [test](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux vérifier la récupération de mes premiers engagements avant la livraison de la revue quotidienne complète.

## Dépendances

- [Story #028](../028-done/story.md) — Vérifier l’isolation avec les instances de test déployées par branche.

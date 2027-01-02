# Story #003 : Préserver et restaurer les données locales

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux que mes données et leur historique survivent aux redémarrages et qu’une sauvegarde puisse être restaurée afin de pouvoir utiliser le cockpit de façon durable.

## Critères d'acceptation

- [ ] Étendre la procédure de #064 sur une copie issue de la migration #049. Vérifier la restauration d’un instantané antérieur avec sa version compatible, puis celle du modèle complet, sans écraser la source ni perdre les rattachements.

- [ ] Les projets, actions, échéances, contextes et événements d’historique sont conservés sur un stockage persistant, indépendamment du cycle de vie des conteneurs.
- [ ] Une sauvegarde de PostgreSQL et des fichiers/livrables persistants concernés peut être produite et identifiée par date et contenu couvert.
- [ ] Un essai documenté restaure la sauvegarde dans un environnement de vérification et contrôle les identifiants, relations, versions et états métier.
- [ ] Une interruption pendant une écriture ne produit pas de succès affiché sans confirmation ; après redémarrage, l’état est relu et toute issue indéterminée est signalée à vérifier.
- [ ] Les garanties s’appliquent à l’instance locale mono-utilisateur ; aucun mécanisme de comptes ou de synchronisation multiutilisateur n’est requis.
- [ ] La sauvegarde inclut les définitions publiées, instances, liens, décisions et dépôts de profils et skills. Restaurer sur une installation vierge sans changer la source.

## Tests automatisés

- Test unitaire : cohérence des références et détection de données restaurées incomplètes.
- Test d’intégration : sauvegarde/restauration avec contrôle des actions, occurrences, historique et contexte.
- Test E2E : redémarrer Compose au milieu d’un parcours confirmé et retrouver les données et le contexte.
- Test de régression : comparer une sauvegarde avant et après migration du modèle, puis vérifier les révisions Git restaurées.

## Documentation

- Compléter la procédure opérateur de #064 avec les données couvertes après migration, la compatibilité des versions et les vérifications après incident.
- Référence : [spécification du cockpit](../../specification/specification.md), « Contraintes » ; [architecture de référence](../../reference/specification-cockpit-local.md), décisions ouvertes des lots 1 et 2.

## Valeur utilisateur

Les décisions et résultats déjà confirmés restent récupérables après panne ou mise à jour de l’application.

## Dépendances

- [Story #064](../064-done/story.md) — Réutiliser la sauvegarde et la restauration vérifiées du socle.

- [Story #002](../002/story.md) — Changer de projet et reprendre son contexte.
- [Story #049](../049/story.md) — Reprendre les actions existantes dans le modèle de pilotage.

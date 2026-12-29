# Story #063 : Consulter les tests et les métriques de chaque build dans Jenkins

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur, je veux ouvrir un build du Jenkins local pour savoir ce qui a réellement été exécuté, comprendre un échec et repérer une régression sans parcourir toute la console ni accéder à la machine de build.

## Critères d'acceptation

- [ ] Depuis l’historique du job, retrouver le build par branche et SHA. Sa page identifie la tentative, son éventuelle relance, le SHA demandé et celui réellement testé. Une collecte de métadonnées seule indique explicitement qu’aucun test n’a été exécuté.
- [ ] La synthèse présente les contrôles prévus dans leur ordre d’exécution, leur commande expurgée, leur durée, leur résultat et un lien vers le diagnostic disponible. Expliquer les étapes bloquées, ignorées ou interrompues. Identifier les résultats réutilisés et leur origine.
- [ ] Le rapport de tests accessible depuis le build détaille par module et suite les tests réussis, en échec, en erreur et ignorés, avec totaux et durées. Pour chaque échec, retrouver le nom du test, le message et la trace expurgée. Inclure les suites Java, web et E2E lorsqu’elles produisent des résultats.
- [ ] Afficher la durée totale, le nombre de tests en échec, la couverture Java et web et les anomalies des contrôles statiques disponibles. Montrer les écarts avec le dernier build comparable de la même branche et identifier cette référence. Signaler toute mesure absente ou non comparable, y compris au premier build.
- [ ] Publier les résultats disponibles même après échec ou interruption. Signaler les rapports incomplets et écarter ceux d’une autre tentative hors réutilisation validée. Conserver la synthèse après nettoyage de l’agent et indiquer les pièces expirées. Respecter les droits de lecture du job et neutraliser les secrets et contenus actifs.
- [ ] Réutiliser les preuves de [#027](../027-done/story.md) sans modifier le verdict de promotion. La consultation fonctionne sans cockpit ni SonarQube. Le suivi après intégration reste couvert par [#059](../059/story.md).

- [ ] Depuis chacun des deux pipelines de [#070](../070-done/story.md), relier les étapes Jenkins aux rapports du build. Dans le job partagé, afficher la branche réelle et les SHA source et cible. Comparer uniquement les tentatives de la même branche, du même dépôt et de profil comparable.

## Tests automatisés

- Intercaler un build de branche B entre deux builds de A puis construire master. Vérifier les liens depuis les étapes, la comparaison A avec A et la séparation des résultats de master.

- Vérifier les totaux sur des suites avec erreurs, tests ignorés, doublons et rapport manquant. Distinguer une couverture de 0 % d’une mesure absente.
- Sur un Jenkins jetable, exécuter deux builds comparables puis changer de profil. Vérifier les écarts, l’absence de comparaison trompeuse et l’isolation des branches et relances.
- Depuis l’historique, ouvrir un test en échec après nettoyage de l’agent. Vérifier aussi un build interrompu et un build limité aux métadonnées. Contrôler les droits, le masquage d’un secret témoin et la neutralisation du HTML injecté.

## Documentation

Illustrer dans le [guide du workflow](../../guides/workflow.md#validation-jenkins-avant-fusion) le chemin du job au test en échec avec les libellés de Jenkins. Expliquer les métriques, la référence de comparaison, la rétention et le recours à `ci.evidence` si une pièce manque.

## Valeur utilisateur

Je peux identifier le contrôle à relancer et vérifier si la correction résout l’échec sans dégrader les autres résultats.

## Dépendances

- [Story #027](../027-done/story.md) — Exploiter le manifeste et les rapports du candidat.
- [Story #070](../070-done/story.md) pour le routage des branches dans les deux pipelines.

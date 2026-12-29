# Story #070 : Valider les branches et master dans deux pipelines Jenkins

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que contributeur, je veux retrouver dans Jenkins le résultat de ma branche avant fusion et celui de la révision réellement intégrée à `master`.

## Critères d'acceptation

- [ ] Pour IA Cockpit, créer exactement deux jobs Pipeline actifs, `iacockpit-branches` et `iacockpit-master`. Versionner les étapes communes et les règles propres à chaque parcours dans la configuration de confiance. Ignorer tout Jenkinsfile fourni par le candidat. Réappliquer la configuration sans doublon.
- [ ] Après un push ou une mise à jour de PR, synchroniser les références autorisées dans le clone de validation isolé. Détecter les changements sans webhook public. Router chaque branche de travail autorisée vers le premier job et exclusivement `refs/heads/master` vers le second. Refuser avant allocation une origine, une référence, un SHA ou un couple job/référence non autorisé. Aucun renommage en `review` requis.
- [ ] Pour une PR, vérifier le SHA publié et le candidat combiné avec la cible exacte. Bloquer les conflits. Dédupliquer les notifications pour une même source et cible, revalider si l'une change et invalider l'accord précédent. Distinguer une relance liée d'un doublon. Une seule exécution active par branche et deux au total, tous jobs confondus.
- [ ] Afficher des étapes Jenkins (`stage`) pour l'admission, les contrôles rapides, Java sous JDK 25, le web, le contrat, la construction, le paquet et la vérification des preuves. Identifier les contrôles combinés et le motif d'un arrêt. Appliquer le [plan complet](../../specification/ci-cd-locale.md#parcours-et-architecture-retenue), y compris les parcours et budgets applicables. Un contrôle limité aux métadonnées ne vaut jamais validation.
- [ ] Relier dépôt, branche réelle, SHA, parents, cible éventuelle, tentative, version du pipeline, build, rapports et empreinte du paquet. Conserver les diagnostics expurgés en échec. Refuser une preuve obligatoire manquante, périmée ou substituée. Préserver la promotion automatique du paquet validé en TEST isolé selon [#028](../028-done/story.md).
- [ ] Sur changement de `master`, valider le SHA intégré, y compris après rebase ou squash, puis rendre son paquet vérifié disponible localement par empreinte. Un succès de branche seul ne qualifie pas ce SHA. Aucune fusion automatique. Le déploiement personnel reste extérieur à Jenkins et soumis à un accord distinct sur la cible, le SHA et l'empreinte.

## Tests automatisés

- Sur Jenkins jetable, soumettre deux branches synthétiques et `master`, répéter un événement après perte de réponse et changer uniquement la cible. Comparer les intervalles, les identités, les réseaux et volumes. Vérifier le refus sans mutation d'une référence inconnue et d'un routage inversé.
- Exécuter un candidat valide puis un test rouge, un conflit, une preuve remplacée et une simple sonde. Vérifier les étapes, l'absence de promotion indue, la conservation de la dernière TEST saine et l'absence d'un secret témoin dans les rapports de succès et d'échec.
- Simuler une intégration avec changement de SHA. Rapprocher le paquet du second pipeline de la révision intégrée et vérifier l'absence d'accès aux données personnelles.

## Documentation

Actualiser le [guide CI](../../../ci/README.md) et le [workflow de fusion](../../guides/workflow.md#validation-jenkins-avant-fusion), y compris les exemples de déclenchement, de relance et de vérification des deux SHA. Détailler les rapports dans [#063](../063-done/story.md).

## Valeur utilisateur

Je sais quelle révision a passé les contrôles et quel paquet je peux essayer.

## Dépendances

- [Story #028](../028-done/story.md) pour la chaîne complète jusqu'à TEST.

# Story #071 : Migrer vers un seul Jenkins permanent et vérifier les builds réels

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que mainteneur, je veux retrouver les deux pipelines sur le Jenkins permanent et retirer les installations de qualification devenues inutiles sans perdre de preuves.

## Critères d'acceptation

- [ ] Produire un inventaire en lecture seule des contrôleurs, agents, observateurs, configurations chargées, versions, jobs, files, builds, volumes et preuves. Comparer le pipeline réellement chargé à la version de confiance attendue. Signaler explicitement une installation limitée aux métadonnées.
- [ ] Identifier le projet permanent et les qualifications par leurs ressources et leur provenance. Examiner notamment `iacockpit-ci`, `closure026` et la qualification #027 observée sous `ci025-…`. Le nom ou le port seul ne suffit jamais à autoriser une suppression. Lister les ressources à conserver, à retirer et à examiner.
- [ ] Qualifier la migration sur une copie isolée avec données synthétiques. Pour les PR de transition, utiliser un Jenkins de confiance déjà qualifié pour une construction complète du SHA publié. Conserver les preuves et l'accord humain avant fusion. Une sonde ou un pipeline issu de la PR ne peut autoriser sa propre intégration.
- [ ] Suspendre les admissions, terminer ou rapprocher les tentatives en cours, sauvegarder configuration, historique, registre et preuves uniques puis tester leur restauration. Basculer vers la version intégrée approuvée avec un seul observateur actif. Archiver les anciens jobs `main`, `master` et `review` avec leurs références consultables. Préserver les jobs hors périmètre.
- [ ] Sur l'instance permanente, constater un vrai build de branche, un test volontairement rouge sur branche témoin et un build du SHA intégré de `master`. Relire étapes, résultats de tests, rapports et empreintes depuis cette instance. Vérifier TEST et l'absence de promotion du build rouge. Recréer le contrôleur avec son volume puis réappliquer la configuration sans perdre l'historique ni doubler les admissions.
- [ ] En cas d'échec, suspendre la bascule, conserver les qualifications et restaurer l'état précédent sans transformer une sonde en validation. Après recette réussie et accord explicite sur l'inventaire de retrait, retirer uniquement les piles inactives attribuées avec certitude et dont les preuves ont été sauvegardées. Signaler chaque retrait différé.
- [ ] Au repos, constater pour cette CI un seul projet permanent, un contrôleur sans exécuteur sur boucle locale et deux agents mono-exécuteurs. Comparer les inventaires avant/après, y compris réseaux, ports et volumes. Préserver application, TEST actives, autres projets et données personnelles. Distinguer tout résidu non résolu d'une qualification en cours.

## Tests automatisés

- Reproduire sur piles jetables une ancienne configuration limitée aux métadonnées et deux qualifications, dont une active. Vérifier la détection, la simulation du retrait et la conservation des témoins étrangers.
- Interrompre la migration après sauvegarde puis après changement de configuration. Restaurer, rejouer deux fois et comparer files, historiques, empreintes et rapports hors ligne. Refuser le retrait si une preuve unique manque ou si une activité reprend entre inventaire et exécution.
- Automatiser la vérification des trois builds de recette et du nombre de services permanents. Conserver le relevé expurgé de la recette réelle avec les URL locales, numéros de builds et SHA.

## Documentation

Publier dans le [guide CI](../../../../../ci/README.md) la procédure de diagnostic, de sauvegarde, de bascule, de retour arrière et de retrait ciblé. Distinguer installation permanente et qualification temporaire.

## Valeur utilisateur

Je peux consulter les résultats sur une seule instance et libérer les ressources des anciennes qualifications en sécurité.

## Dépendances

- [Story #070](../../../070-done/story.md) pour les deux pipelines à installer.

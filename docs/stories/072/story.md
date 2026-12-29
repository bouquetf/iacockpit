# Story #072 : Suivre les PR, les builds et la qualité dans Jenkins

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur ou responsable QA, je veux voir dans Jenkins quelles pull requests attendent une action, où leur validation s’est arrêtée et comment la qualité évolue après intégration, afin de décider quoi examiner en premier.

## Proposition de tableau de bord

Une vue « Dev et QA » sur le Jenkins permanent rassemble `iacockpit-branches` et `iacockpit-master`. La première ligne résume la période sélectionnée. Une ligne par PR donne accès à son parcours et au détail du build. Les tendances de master restent visibles dans un panneau distinct.

| Exemple fictif | Révision | Dernière exécution | Action à examiner |
| --- | --- | --- | --- |
| PR 101 ouverte | a13bc02 | Build 42 en échec | Ouvrir les deux tests web en échec |
| PR 102 en revue | b62ef17 | Build 43 réussi sur une ancienne cible | Revalider le candidat actuel |
| PR 103 fusionnée | d91fa03 | Build master 18 réussi | Analyse SonarQube en attente |

Parcours proposé, adapté aux étapes réellement exécutées et à leur ordre dans le [pipeline](../../../ci/jenkins/Jenkinsfile) :

```mermaid
flowchart LR
    A[Branche ou PR] --> B[File et admission]
    B --> C[Contrôles rapides]
    C --> D[Java, web et contrat]
    D --> E[Build et paquet]
    E --> F[Candidat combiné si cible connue]
    F --> G[QA et vérification des preuves]
    G --> H[TEST si applicable]
    H -. Décision humaine .-> I[PR fusionnée]
    I --> J[Build master]
    J --> K[Qualité SonarQube]
```

Évaluer [Dashboard View](https://plugins.jenkins.io/dashboard-view/) pour regrouper les jobs, [Pipeline Graph View](https://plugins.jenkins.io/pipeline-graph-view/) pour le détail des étapes, [JUnit](https://plugins.jenkins.io/junit/) et [Coverage](https://plugins.jenkins.io/coverage/) pour les rapports de #063 et [SonarQube Scanner](https://plugins.jenkins.io/sonar/) pour #059. Vérifier compatibilité, droits et effets sur le verdict avant d’activer une extension. Compléter dans Jenkins la corrélation PR et SHA que les graphiques par job partagé ne permettent pas d’établir. Aucun service de tableau de bord supplémentaire.

## Critères d'acceptation

Appliquer la [spécification CI](../../specification/ci-cd-locale.md#tableau-de-bord-dev-et-qa) et les [obligations transversales](../../specification/exigences-non-fonctionnelles.md) selon le [plan](../plan-implementation.md#tableau-de-bord-jenkins).

- [ ] **C1 — Vue unifiée (T1, T4).** Depuis l’accueil Jenkins, filtrer par période, branche, PR, SHA et état. Inclure les branches sans PR et les PR sans build. Montrer numéro et lien GitHub, titre, auteur, source, cible, âge, état de revue et de fusion, dernier build, relances et motif de blocage. Distinguer brouillon, ouverte, fermée et fusionnée. Afficher l’heure de synchronisation.
- [ ] **C2 — Traçabilité (T2, T3).** Jenkins fait foi pour le verdict et les mesures. Rapprocher les métadonnées GitHub en lecture seule du dépôt, des SHA source et cible, du SHA testé, des parents, de la tentative, du pipeline et de l’empreinte du paquet. Relier séparément le SHA intégré et son build master, y compris après squash ou rebase. Signaler toute association incertaine. Un changement de tête ou de cible périme le résultat précédent. Aucun résultat IDE, même agrégé ou utilisé en secours.
- [ ] **C3 — Parcours (T2, T4).** Actualiser le graphe pendant le build. Montrer attente, exécution, réussite, instabilité, échec, interruption et étapes ignorées ou bloquées avec durée et raison. Ouvrir le diagnostic expurgé, la suite ou le test concerné, les résultats Playwright et axe et l’instance TEST quand ils existent. Distinguer contrôle réutilisé, sonde sans tests et exécution réelle. Séparer verdict CI, revue humaine et fusion.
- [ ] **C4 — Performance (T1).** Afficher volume et tendance des builds par état, file en attente, agents occupés et capacité, temps d’attente et durées totale et par étape (médiane et p95), étapes les plus souvent en échec, âge des PR ouvertes et délai ouverture–fusion des PR fusionnées. Calculer le taux de réussite sur les succès, échecs et builds instables terminés. Compter les relances comme tentatives distinctes, les interruptions à part et exclure les sondes. Afficher période effective, effectif, unités et données manquantes.
- [ ] **C5 — Qualité (T1, T2).** Tracer les tests réussis, en échec, en erreur ou ignorés, les nouvelles régressions, la couverture Java et web et les anomalies statiques. Comparer à périmètre, branche et profil identiques. Pour master, afficher sur le build et dans la vue le statut standard du Quality Gate, les problèmes, la dette, la duplication et la couverture globale et du nouveau code, avec lien vers l’analyse exacte. Ne jamais attribuer le résultat master à une PR. Distinguer zéro, absence et mesure non comparable.
- [ ] **C6 — Continuité et droits (T2, T3).** En cas de panne GitHub ou SonarQube, dater la dernière donnée connue et signaler la lacune. Après reprise, ne perdre ni doubler une tentative et ne pas écraser un état plus récent. Conserver les synthèses expurgées après échec et nettoyage selon la rétention configurée, signaler les pièces expirées. Respecter les permissions Jenkins côté serveur, y compris pour les totaux et liens. Neutraliser le contenu actif. La vue ne déclenche ni build, ni fusion, ni promotion et ne change aucun verdict.
- [ ] **C7 — Lecture (T4).** Fournir un équivalent textuel des graphiques, des commandes nommées, un focus visible et ordonné et des états explicites sans dépendre de la couleur. Signaler le chargement sans perdre les filtres ni le focus.

- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-007 NFR-A-011 NFR-E-001 NFR-E-006 NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009

## Tests automatisés

- **T1 — Unitaire.** Intercaler deux branches et master. Vérifier filtres, percentiles, périodes vides et variations. Deux succès, un échec, un instable, une interruption et une sonde donnent 50 % sur quatre résultats. Injecter une mesure IDE contradictoire puis retirer la mesure CI. Vérifier son exclusion dans les deux cas.
- **T2 — Intégration.** Sur Jenkins isolé, simuler PR sans build, échec web, relance verte, nouvelle cible, fusion et analyse master. Vérifier les liens et SHA. Couper les deux sources externes, rejouer les événements en double et dans le désordre, redémarrer puis comparer les synthèses et relire le diagnostic hors ligne après nettoyage.
- **T3 — Régression.** Avec des données synthétiques, tester accès refusé, titre HTML et secret témoin sur succès et échec. Contrôler les journaux et inventaires avant et après. Vérifier une exécution par branche et deux au total, sans accès croisé. Omettre puis substituer une preuve obligatoire et vérifier le refus de promotion et sa trace malgré un Quality Gate vert.
- **T4 — E2E Playwright.** De la vue à la trace du test rouge puis au bilan master, vérifier clavier, pointeur, noms accessibles, retour du focus, attente et absence de mutation à 1280, 1440 et 412 px CSS, sans survol sur mobile. Mesurer un contraste texte normal ≥ 4,5:1. Comparer les rapports axe, analyser les cas indéterminés et vérifier l’absence de nouvelle violation.
- **T5 — Qualité de réalisation.** Comparer compilation, typage et lint, tester les frontières de modules modifiées et les cycles interdits. Joindre la revue SOLID, DRY, KISS et YAGNI et une régression par correction automatisable.

## Documentation

À la livraison, illustrer les parcours dans le [guide CI](../../../ci/README.md) et le [workflow de fusion](../../guides/workflow.md#validation-jenkins-avant-fusion). Documenter les sources, formules, limites de rétention, droits, extensions et pannes. Créer le guide fonctionnel de la story et renseigner le journal des changements.

## Valeur utilisateur

Je peux retrouver le test qui bloque une PR, vérifier si le dernier succès concerne encore son candidat et suivre la qualité après fusion sans ouvrir l’IDE.

## Dépendances

- [Story #063](../063-done/story.md) pour les rapports Jenkins par build et les comparaisons fiables.
- [Story #059](../059/story.md) pour l’installation de SonarQube et les analyses de master.
- [Story #071](../071-done/story.md) pour le Jenkins permanent et ses deux pipelines.

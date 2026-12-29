# Tâche 001 — Cohérence du résultat et des preuves

Sur story/071, HEAD 7700bd50af7a67611b3de50504ccb72feba6478d. Candidat 97635c0c87c4a6db9ae016c2e985d76f8fa93de1d0f2363598610b59dc23d24e. Reprise autorisée après le [cycle 002](../002/bilan.md) sur [J03](../../validation/2026-12-29-130753-7700bd5/J03.md). Les [missions](missions.json) isolent auteur et contrôleurs. Depuis la racine, Python 3.13.7, JDK 25 et Docker local sur données synthétiques uniquement.

## Changements et relecture

a1 a reproduit cinq échecs d'assertion sur les cas ciblés avant correction, code 1, sans journal initial conservé. Un succès pouvait être accepté avec la seule trace d'une interruption ou un passage combiné bloqué. ci/migration_backup.py retient désormais le verdict du dernier passage vérifié. Chaque succès géré 027 hors sonde exige PASS. La sauvegarde et la simulation appliquent le même contrôle. ci/test_migration.py couvre les refus et les cas légitimes. Le [guide CI](../../../../../ci/README.md) indique de refaire l'inventaire avant export. Les anciennes copies doivent être préservées, les entrées sans verdict ne sont plus comparables strictement.

r1 a vérifié les trois empreintes, les consommateurs et douze cas en mémoire dont les sondes et les échecs légitimes. Relecture favorable. q1 confirme les contrôles des six modules par compilation en mémoire, git diff --check et le workflow, code 0. Ruff, Pyright et inspection IDE complète non attestés. Aucune modification du client ou des règles de promotion.

## Exécutions indépendantes

- `python -B -m unittest -v ci.test_migration` après correction. 22 tests réussis, auteur en 18,678 s puis q1 en 16,997 s, code 0 sans omission. Les permissions Windows imposent une exécution autorisée hors bac pour les répertoires temporaires. Journal privé tmp/q1-cycle3.log, SHA-256 91f6b86815862008e90aadbec83a0abefeb38f82c9ddb5f44da5d9f1521e6794.
- `python -B ../../tmp/lot071-058-039/cluster.py ci.test_cluster.ClusterTests.test_migration_archives_only_attributed_jobs` après correction. Un succès en 193,223 s, code 0. Réseau 10.237.1.0/24 réservé aux piles jetables. Journal tmp/restore-cycle003.log, SHA-256 418236ea4899e88bdcd7c00a41e6324a50ccce9640011681df845e72fe617b54.
- `python -B ../../tmp/lot071-058-039/cluster.py ci.test_ci ci.test_sync ci.test_cluster.ClusterTests.test_job_configuration_restart ci.test_cluster.ClusterTests.test_stage_replies_and_offline_diagnostics ci.test_cluster.ClusterTests.test_target_admission_before_allocation ci.test_cluster.ClusterTests.test_real_cluster ci.test_cluster.ClusterTests.test_authorization_after_executor_wait ci.test_cluster.ClusterTests.test_synchronized_roles_and_lost_acknowledgement` réussit les 62 contrôles en 629,021 s, code 0 sans omission. Journal tmp/071-regression3.log, SHA-256 727e07f7902a6d2369df7d73922b64b79680ed23802ed56a21a416620b8f7c9e. Ce lot de régressions et la qualification ont été lancés en parallèle de la correction. Ils n'exercent pas les trois fichiers modifiés. Seuls les contrôles ciblés après correction établissent le comportement J03. Les deux appels cluster.py reprennent unittest avec sous-réseaux explicites 10.237.0 et 10.237.1 et chemin Compose absolu.

## Contrôles non fonctionnels

- NFR-S-001 et NFR-S-004. Contrôles d'admission et suivi des permissions dans les suites cluster et migration. Les refus de sauvegarde et simulation rapprochent résultat, tentative et preuve. Droits sur cible réelle non vérifiés.
- NFR-S-002 et NFR-S-006. Données fictives, témoins étrangers, masquage des jobs inconnus et contrôles de marqueurs dans les suites. Les traces privées restent hors Git, pas de conclusion sur les journaux de production.
- NFR-R-001, NFR-R-002 et NFR-R-005. Double restauration sur volumes neufs à partir de la sauvegarde commune initiale, interruptions après sauvegarde puis modification. Deux rejeux par restauration sans duplication, témoins, journaux et autorisations conservés selon tmp/restore-cycle003.log.
- NFR-R-003 et NFR-R-004. Les altérations, la reprise d'activité et les preuves absentes ou incohérentes produisent un refus sur fixtures. Refaire l'inventaire avant export. Les conflits réels sur l'installation permanente ne sont pas éprouvés.
- NFR-C-002, NFR-C-003 et NFR-C-010. Les suites jetables vérifient les files et les exécuteurs. Les intervalles par branche, la limite de deux exécutions, l'unicité après recréation et l'isolation sur site restent des mesures de 002.
- NFR-C-006 et NFR-C-007. Les tests de migration rapprochent les SHA, le résultat et le verdict final et refusent les substitutions. Aucune promotion réelle déduite des essais de qualification.
- NFR-C-008 et NFR-C-011. Les rapports et journaux privés sont conservés. Le test vérifie la suppression des volumes de restauration et des ressources projet. Le relevé terminal des groupes Jenkins complète ce contrôle. Les temps de détection et d'exécution par tentative et la consommation permanente restent à mesurer.


## Qualification et décision

`python -B -m unittest -v ci.test_qualification` sur références synthétiques issues de 7700bd5, CI_CANDIDATE_SHA égal à HEAD, exécuteur et navigateur vérifiés du [cycle 002](../002/task-001.md). Attribution explicite de réseaux via tmp/infra et CI_TEST_POOL. Six tests en 1 528,509 s, code 0 sans omission. Branche verte, refus Java et conflit attendus, master synthétique, rejeu, refus d'une cible TEST défaillante et rejet des seules métadonnées confirmés. Trois passages de 45 cas avec 13 contrôles axe chacun, sans violation, trace absente ou contrôle incomplet. Relecture hors ligne dans build/070/qualification-bf9f90a8c57a43dd8e1de7bb45e15fa2. Journal tmp/qual-cycle003.log, SHA-256 07f14f97b7c66d2c5228e4bd040c21abdcc99987f91ebaedce7f82c9ea0f2e9a.

Les 91 contrôles distincts ont réussi sur les périmètres indiqués. Aucune assimilation à la recette permanente. L'inventaire final ci.migration.resources() en lecture seule retrouve les [effectifs initiaux](../001/inventaire-initial.md) pour les quatre groupes, plus le seul groupe temporaire ci025-f93600 rattaché à la PR 65 de 039 en cours. Aucun groupe supplémentaire attribuable à 071. Aucune suppression de ressource préexistante. Les dix empreintes produit, cinq qualité et trois dépendances sont inchangées.

Après vérification du prompt, clôture technique sous [task-001-done.md](../../story/task-001-done.md). Relecture r1 et contrôle q1 distincts. Aucune reprise complémentaire ni substitution de profil.

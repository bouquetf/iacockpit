# Tâche 005 · Ouverte

[Critères et commandes](../../story/task-005-done.md) · [Missions](missions.json)

a355 fix_outillage et r355 qa_statique favorables sur les paires de diagnostics. exec355 qa_execution et inc355 qa_increment confirment l’échec du build. Réservation start révision 9, preuves build/reprise/full035/{reservation.json,gradle.log,web.log,results.csv,exit.txt} et XML UpgradedMutationTest. Les commandes de la tâche avec --no-build-cache --rerun-tasks pour Gradle renvoient 1 pour le build (4 min 1 s) et 0 pour Vitest (92/92 en 9,86 s).

158 résultats Java réussis, une erreur d’initialisation classée échec, aucun test déclaré ignoré. Depuis 1.3.0, les migrations 1.4.0 et 1.5.0 réussissent. UpgradedMutationTest.java lignes 81 et 82 attend toujours une seule migration vers 1.4.0. Les contrôles historiques et les étapes suivantes du build restent à vérifier. Aucun changement de règle, test ou migration dans cette tâche.

La commande exacte errors-v1 passe (quatre paires, 0 régression) ainsi que workflow. build/validation/035-final/refresh.py compare la base 0178e43 au relevé isolé en vérifiant les sources et les différences documentaires, puis actualise summary.json. Avertissements JVM et paquets répartis entre modules conservés dans les journaux. NFR de qualité non entièrement satisfaites. 001 et 005 restent ouvertes.

NFR-Q-001 NFR-Q-007 NFR-Q-009

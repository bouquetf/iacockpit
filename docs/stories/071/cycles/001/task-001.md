# Reçu 001 — Migration Jenkins

Branche story/071, base 7700bd5. Travail initial a1 dans ci/, relectures r1 et q1, reprise unique a2, relectures r2 et q2. Les horaires des commandes figurent dans les rapports disponibles, durées individuelles non relevées.

## Critères et observations

- C1 et C2. Le module migration_inventory compare ressources et scripts. [Inventaire réel partiel](inventaire-initial.md) confirmé par resources() sur quatre groupes. Les trois contrôleurs refusent la lecture anonyme. Aucune conclusion de propriété sur cette seule base. Le script init.groovy désactivait tous les jobs non configurés. Il vérifie désormais la provenance. Fichiers supplémentaires dans ci/jenkins et ci/fixtures.
- C3 et C4. migration_backup et migration vérifient le registre, les sauvegardes et les reprises. Le test Cluster initial vérifie deux recréations, l’archivage des anciens jobs et la conservation d’un job étranger, code 0 en 31,337 s. La première tentative avait échoué à l’allocation réseau. Les essais suivants utilisent uniquement un fichier Compose temporaire dérivé, avec chemin de build absolu et IPAM explicite sur trois sous-réseaux libres par pile. Aucun changement de réseau permanent.
- C5 à C7. migration_receipt rapproche les trois résultats attendus et les preuves de TEST. La simulation ne supprime rien. Procédure dans ci/README.md. Les tests de simulation ne remplacent pas la recette permanente.
- Avant reprise, q1 a reproduit la perte non signalée d’historique TEST. r1 a identifié des preuves incomplètes acceptées. Après reprise, python -B -m unittest ci.test_migration ci.test_ci.MonitorTest ci.test_sync réussit, 66 tests en 39,468 s. Vérification des XML et journaux, des autorisations en attente et des transitions TEST. git diff --check réussi.
- Sur le candidat cac8c9b7, r2 constate que l’existence et le contenu des fichiers des revues TEST ne sont pas systématiquement vérifiés. La restauration du registre et celle du volume ne sont pas démontrées ensemble depuis l’état initial.
- Le test enrichi ci.test_cluster.ClusterTests.test_migration_archives_only_attributed_jobs échoue après 39,122 s sur Jenkins jetable. Le contrôle controller_archive dans migration_backup.py refuse la configuration avec Changed pipeline avant réinjection sur volume neuf. Rapport tmp/cluster071-restore.log, code 1. Le succès initial ne couvre pas ce contrôle.

La tâche reste ouverte. Aucune opération de bascule ni de retrait. La recette 002 dépend de 001 et demeure suspendue. La synthèse des essais de régression figure dans le [suivi](suivi.md).

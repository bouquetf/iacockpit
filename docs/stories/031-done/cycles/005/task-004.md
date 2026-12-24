# 004 · Comparaison finale

Sur e1d4fa6, 24 décembre vers 15 h 00–15 h 05 CET. a031e4 (fix_outillage), i031e4 (qa_increment) et r031e4 (qa_statique) favorables pour le périmètre contrôlé. Aucun changement de code ni de réglage IDE. Modèles non attestés.

python -B build/validation/031-005-4/verify.py code 0. Voir evidence.md, coverage.csv, reference.csv, candidate.csv et result.txt. Les 170 empreintes concordent. Les 38 chemins analysés et le retrait sont retracés. Les huit analyses hors sources Java Gradle sont reprises à empreintes identiques, dont la fixture injectée et la fin effective de TypeScript attestée par 031-004-4/webRunner/tsVerified.txt. Plugin PowerShell spécialisé non attesté.

Les quatre comparaisons du [suivi](suivi.md) passent sur ea3d284 vers e1d4fa6. Les cinq fichiers Java modifiés depuis 004 sont réinspectés sous IDEA IU-263.9005.84 Project Default Git. 57 puis 68 sources, 50 avertissements inchangés dont 14 ciblés, deux résolus, aucun nouveau, aggravé ou faible. Les six alertes du cycle précédent ont disparu. Checkstyle 10.26.1, TypeScript 5.9.3 et ESLint 10.17.0 sans diagnostic. Les sorties de collecte fedeb9f1 restent attribuées à leur état. Les empreintes de revue 138df800 puis e6efe0f1 reflètent aussi les changements du suivi administratif. Aucune attestation du futur commit.

[Tâche terminée](../../story/task-004-done.md).

# Préparation de la livraison

Après le [cycle 003](cycles/003/bilan.md), reprise isolée sur `172ae95fc9a1e09960a71fac6e105af2f3a0ae76`. Les anciens résultats portent sur la copie précédente. Les chemins locaux des instantanés ont été rendus relatifs dans la copie de livraison.

## Correction documentaire [008](story/task-008-done.md)

[M02](validation/2026-12-29-0221-9a7b13e/M02.md) traité après l’audit. Pour NFR-C-006, la procédure du [guide CI](../../../ci/README.md) préserve les autorisations et distingue l’historique des nouvelles admissions. Pour NFR-C-008, elle documente sauvegarde et retour hors ligne, déduplication et relance liée. Migration du registre v4 à v6 vers v7 vérifiée par lecture du code. Test synthétique v6 sous Python 3.13 réussi avec `python -B -m unittest ci.test_ci.MonitorTest.test_returning_target_after_v6_migration_is_reserved_once`. Contrôles `python -B tools/workflow.py --story 070` et `git diff --check -- ci/README.md` réussis. Relecture indépendante favorable de qa_regression (review8). Aucune migration permanente.

## Compatibilité

Le parcours clavier conserve la largeur mobile de 412 px et les contrôles de reprise de la liaison. La vérification indépendante utilise `--promotion-only` sans mise en file. La demande TEST reste distincte. La dispense B09 reste limitée à Jenkins local non exposé. Réexaminer ce point avant tout élargissement des accès.

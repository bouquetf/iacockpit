# Préparation de la livraison

Après le [cycle 003](cycles/003/bilan.md), reprise isolée sur `172ae95fc9a1e09960a71fac6e105af2f3a0ae76`. Les anciens résultats portent sur la copie précédente. Les chemins locaux des instantanés ont été rendus relatifs dans la copie de livraison.

## Correction documentaire [008](story/task-008-done.md)

[M02](validation/2026-12-29-0221-9a7b13e/M02.md) traité après l’audit. Pour NFR-C-006, la procédure du [guide CI](../../../ci/README.md) préserve les autorisations et distingue l’historique des nouvelles admissions. Pour NFR-C-008, elle documente sauvegarde et retour hors ligne, déduplication et relance liée. Migration du registre v4 à v6 vers v7 vérifiée par lecture du code. Test synthétique v6 sous Python 3.13 réussi avec `python -B -m unittest ci.test_ci.MonitorTest.test_returning_target_after_v6_migration_is_reserved_once`. Contrôles `python -B tools/workflow.py --story 070` et `git diff --check -- ci/README.md` réussis. Relecture indépendante favorable de qa_regression (review8). Aucune migration permanente.

## Compatibilité

Le parcours clavier conserve la largeur mobile de 412 px et les contrôles de reprise de la liaison. La vérification indépendante utilise `--promotion-only` sans mise en file. La demande TEST reste distincte. La dispense B09 reste limitée à Jenkins local non exposé. Réexaminer ce point avant tout élargissement des accès.

## Intégration dans master

La [PR 63](https://github.com/bouquetf/iacockpit/pull/63) a intégré `27140d226c96df5dedf21f7d653763aba5cf1227` par squash dans `222f6bf76d533bdaff38b7d946d06fdba34561f3`. Les arbres sont identiques. Jenkins de confiance review n° 1, tentative `80ff2d66f35046ffb74b3ab68c693bb7`, SUCCESS et Promotion PASS. Le paquet vérifié porte l’empreinte SHA-256 `012d7e56d5ed8e62ae4a6de5c12df94d852560f4ba1d23040c198b5f19b88322`. Aucun déploiement personnel.

Le [résultat du cycle avant livraison](cycles/003/resultat-avant-livraison.json) conserve la tâche facultative 008 alors ouverte. La [liste actualisée](cycles/003/resultat.json) tient compte de sa clôture après l’audit dans la PR 63. Le verdict et la réserve B09 restent inchangés.

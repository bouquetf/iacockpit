# 001 close — 20h01 à 21h20, 97325e7

C1 C4 C5 N1. a1 (20h01–05), i1 (20h06–08), r1 (20h08–10), reprise a1b (20h11–17), i1b et r1b (20h17–24). Sessions distinctes, modèles non exposés. Auteurs limités à ci/evidence.py, ci/test_broker.py, ci/test_build.py, ci/README.md. Relecteurs sans écriture. Git diff --check OK malgré avis CRLF. Empreintes Git finales dans cet ordre 08d5fbb4, 08f789a2, 92ff2382, 96c60cb0.

Trois substitutions vertes reproduites avant correction par test_foreign_green_report_with_recomputed_digest. 83 tests locaux verts. r1 a reproduit la perte de clientSha256 et une durée flottante acceptée. Sept échecs ciblés avant reprise, 85 tests locaux verts ensuite, confirmés par i1b. r1b favorable. Réserve préexistante sur le motif des étapes bloquées si modification directe du stockage de confiance.

Coordinateur, Python 3.13, Jenkins Docker jetable hors bac Windows. `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` code 0 sur premier état (91 tests, 2219,752 s), puis code 0 sur état relu (93 tests, 2220,912 s). `python -B tools/workflow.py` code 0. Manifestes v3 contextualisés et consultation historique conservée. Aucun droit de promotion. Validation interne, hors build de livraison.

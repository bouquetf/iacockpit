# 002 close — B01 et B02

Base 97325e7, cycle 002. a2 story_realisation 23h04–11, i2 qa_increment et r2 qa_robustesse 23h11–15. Contextes vierges, modèles non exposés. Changements limités à ci/ dans broker.py, evidence.py, source.py, registry.py, jenkins/Jenkinsfile, test_broker.py, test_ci.py, test_cluster.py et README.md. Pas de modification étrangère. Les 15 empreintes Git des fichiers CI modifiés ont été revérifiées après la suite.

Avant correction, 12 échecs et 2 erreurs de collision. Après correction, code 0 sur `python -B -m unittest ci.test_broker.CombinedTests.test_interrupted_combined_reports ci.test_broker.CombinedTests.test_interrupted_source_reports ci.test_broker.CombinedTests.test_interrupted_initial_source ci.test_ci.MonitorTest.test_target_ref_pattern`. i2 confirme deux reprises BLOCKED sans résidu en 27,843 et 7,264 ms et 101 tests locaux. r2 favorable, 41 370 comparaisons du prédicat sous Python. Pas de reprise supplémentaire. Sans premier manifeste, aucune identité de runner inventée. Préserver la clé avec cible pour la mise à jour de l’ADR 002.

Coordinateur, Python 3.13, Jenkins Docker jetable, JDK 25. `python -B -m unittest ci.test_cluster` code 0, 3 tests en 131,657 s, dont 15 cas par mode. `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` code 0, 110 tests en 2578,129 s. Contrôles de nettoyage réussis, deux agents au pic sans chevauchement par branche, trois admissions sous 60 s, durées sous 30 min. Une série N4 sur ce diff, aucune attestation de livraison. `python -B tools/workflow.py` et `git diff --check` codes 0, avis CRLF. Extrait N4 en ms.

```
6cc8735b0a314b45a58c9c59ce71b1f0 admission delay (ms) 161
7d5f20beedd8404b90f81a1d0372c5a5 admission delay (ms) 160
6cc8735b0a314b45a58c9c59ce71b1f0 admission delay (ms) 161
7d5f20beedd8404b90f81a1d0372c5a5 admission delay (ms) 160
8f93917932e244fc8a09d64f05505222 admission delay (ms) 81
Batch complete: 3 attempts in 271.8s
6cc8735b0a314b45a58c9c59ce71b1f0 verification (ms) 108
7d5f20beedd8404b90f81a1d0372c5a5 verification (ms) 66
8f93917932e244fc8a09d64f05505222 verification (ms) 71
Targeted Jenkins intervals [{'job': 'main', 'agent': 'agent1', 'start_ms': 1798152667941, 'end_ms': 1798152934167, 'duration_ms': 266919}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798152667941, 'end_ms': 1798152804289, 'duration_ms': 137018}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798152804474, 'end_ms': 1798152938003, 'duration_ms': 133680}]
```

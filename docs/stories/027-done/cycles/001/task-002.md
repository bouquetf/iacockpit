# 002 ouverte, 21h20 à 22h17, 97325e7

a2 (21h20–29), i2 et r2 (21h29–33), a2b (21h33–37), i2b et r2b (21h37–45, plages majorées). Sessions distinctes, modèles non exposés. Périmètre ci/ respecté. Fichiers README.md, broker.py, client.py, evidence.py, isolation.py, jenkins/Jenkinsfile, jenkins/init.groovy, registry.py, snapshot.py, source.py, test_broker.py, test_ci.py, test_python_checks.py et test_build.py. Tests Git, SQLite, Python puis Docker. Aucun changement de la CI permanente.

Avant, target refusée. Désormais double contrôle en divergence et réutilisation en avance rapide. Migration v5, rejeu, conflit, redémarrage. 92 tests locaux verts. r2 a relevé FileNotFoundError à la création du manifeste combiné, reproduit puis corrigé sur reprise unique. i2b confirme 95 tests hors Docker. Relecture r2b défavorable N1. Sonde supplémentaire coordinateur sur disque, code 1. Dans CombinedTests après commit right -1, admit, finish_source, step combined-quick et lane.release, écrire un octet { dans combined/java.json.pending. Après deux broker.recover, verify_manifest retourne deux fois BLOCKED mais le fichier subsiste. Aucun faux succès, zéro résidu non tenu.

Coordinateur, Python 3.13.7 et Jenkins jetable. `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` code 0, 104 tests en 2438,289 s. `python -B tools/workflow.py` et `git diff --check` code 0. N4 sur trois tentatives synthétiques, reprise de l’observateur, pic deux et aucun chevauchement par branche. Durées en ms. Extrait de test_targeted_builds_after_observer_restart, les admissions initiales sont relues après reprise.

```
cb5abb09d00a4efba4c3a32c2f6aaa28 admission delay (ms) 154
c0bbf79ca03247cfb63ce40e2424e8f7 admission delay (ms) 144
cb5abb09d00a4efba4c3a32c2f6aaa28 admission delay (ms) 154
c0bbf79ca03247cfb63ce40e2424e8f7 admission delay (ms) 144
c0f1151e8d35440f911275b781c09fc0 admission delay (ms) 77
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-quick PASS 43174 verified
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-java PASS 26718 verified
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-web PASS 4288 verified
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-contract PASS 15316 verified
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-build PASS 9348 verified
agent2 cb5abb09d00a4efba4c3a32c2f6aaa28 combined-package PASS 4114 verified
Batch complete: 3 attempts in 247.7s
cb5abb09d00a4efba4c3a32c2f6aaa28 verification (ms) 100
c0bbf79ca03247cfb63ce40e2424e8f7 verification (ms) 72
c0f1151e8d35440f911275b781c09fc0 verification (ms) 65
Targeted Jenkins intervals [{'job': 'main', 'agent': 'agent2', 'start_ms': 1798146671543, 'end_ms': 1798146916372, 'duration_ms': 245477}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798146671543, 'end_ms': 1798146795746, 'duration_ms': 124862}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798146795972, 'end_ms': 1798146918492, 'duration_ms': 122697}]
```

# Tâche 014

bf0c614 avec incrément sur story/026-build, 23–24 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B11. a414 story_realisation 00 h 38–01 h 24. Modifications ci/source.py, ci/jenkins/init.groovy, ci/test_ci.py, ci/test_broker.py, ci/test_cluster.py et ci/README.md. Avant 53 tests verts, 7 témoins rouges et expiration réelle à 23,40 s sur délai réduit à 20 s. Après 57 tests verts en 110 s et 74 tests en 2222,436 s codes 0 build/a414-*.log. 65 caractères refusés en ligne et hors ligne avant soumission, à 64 réponse quick du courtier. Project Default a414 et IntelliJ a414-ide.json sur chemins absolus, zéro diagnostic. Sur chemin relatif avant modification, avertissement de typage sur la ligne 26 inchangée, non reproduit en chemin absolu avant et après. Deux fois six PASS, 8 XML sans diagnostic, 3,99 CPU sonde, 2,61 Gio mémoire, 840 Mio temporaires. 70 identifiants sans résidu.
i414 qa_increment 01 h 24–01 h 26, limites et migration v4 simulée en mémoire. r414 qa_regression 01 h 26–fin de revue favorable sur diagnostic et migration. Aucune écriture des lecteurs. Redémarrage Jenkins vérifié séparément de la migration de registre simulée. Pour le guide, migration préalable avec ancienne installation indispensable pour noms incompatibles y compris hors référence surveillée, pas de troncature ou rejeu, retry indisponible sur ancien job.
Destination task-014-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests ci.test_ci.MonitorTest ci.test_cluster.ClusterTests
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

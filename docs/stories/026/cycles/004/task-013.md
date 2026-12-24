# Tâche 013

bf0c614 avec incrément sur story/026-build, 23–24 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B10. a413 story_realisation 20 h 25–23 h 18. Modifications ci/broker.py, ci/evidence.py, ci/test_broker.py et ci/test_build.py. Deux faux succès et six erreurs de relecture reproduits. Ciblé initial code 1 après 762,563 s, deux faux succès Jenkins. Sonde complémentaire et 27 tests unitaires verts. Délai collectif 700 s sous charge externe, ciblé code 1 en 728,180 s et suite code 1 en 1882,460 s. Deux nouveaux cas isolés avec submit existant, lot initial et seuils préservés. Ciblé final 28 en 1013,599 s et suite 70 en 2145,833 s codes 0. build/a413-results.md et build/a413-final-*. Inspection initiale deux diagnostics corrigés, Project Default a413c zéro diagnostic, empreintes vérifiées. Deux refus en 47592 et 44034 ms, gateway-green réussi, 2 × 6 PASS d4a9fc85. 123 relevés, 8 XML sans diagnostic, 2801070080 octets, 860428 Kio, 4 CPU configurés. Estimation 4,05 sur intervalle court, 3,215 sur cinq.
i413 qa_increment 23 h 18–23 h 20, 15 tests courts verts. r413 qa_robustesse 23 h 20–fin de revue favorable sur diagnostic, confidentialité, reprise et quota, pic instantané inconnu. Aucune écriture des lecteurs. Pour le guide, les refus restent consultables après reprise, une archive altérée bloque consultation et reprise.
Destination task-013-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

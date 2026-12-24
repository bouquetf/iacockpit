# Tâche 012

bf0c614 avec incrément sur story/026-build, 23–24 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B09. a412 fix_outillage 23 h 22–00 h 34. Modifications ci/evidence.py, ci/test_broker.py et ci/test_build.py. Ciblé 13 verts en 982,942 s avant, puis trois échecs des tests enrichis code 1. Linux npm ci --offline et npm test 77 succès, résultat mandatory warning avant puis verified après, ANSI et témoin 25 conformes. Après 13 tests en 997,013 s, 27 tests EvidenceTests et AdmissionTests en 2,709 s puis 70 tests en 2152,723 s codes 0. build/a412-*.log. Project Default a412 zéro diagnostic, empreintes vérifiées. Deux fois six PASS ddacefdf, refus quick et web en 52977 et 5024 ms. 134 relevés, 8 XML sans diagnostic, 2784030720 octets, 860180 Kio, 4 CPU configurés. Estimation 4,05 sur intervalle court en interne, 3,996 pour sonde externe. Pics instantanés inconnus.
i412 qa_increment 00 h 34–00 h 36, 10 tests et 480 variantes conformes. r412 qa_regression 00 h 36–fin de revue favorable sur diagnostic et confidentialité. Aucune écriture des lecteurs. Pour le guide, un chemin caché de résultat Vitest contenant warning est accepté, un véritable avertissement reste bloquant.
Destination task-012-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

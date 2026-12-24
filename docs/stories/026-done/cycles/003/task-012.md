# Tâche 012

bf0c614 avec incrément sur story/026-build, 23 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B09. a312 fix_outillage 18 h 03–19 h 08. Modifications ci/evidence.py, ci/test_broker.py et ci/test_build.py. Avant cinq échecs en 899 s, code 1. Après 13 tests en 884,148 s, 68 tests en 1991,142 s code 0. build/a312-*.log. Project Default a312 zéro diagnostic. i312 qa_increment et r312 qa_regression 19 h 08–19 h 11 reproduisent des refus sur chemins avec @ et +. Sans écriture.
a312b fix_outillage 19 h 12–19 h 58. Reprise unique sur ci/evidence.py et ci/test_broker.py. python -B -m unittest -v ci.test_broker.EvidenceTests.test_vitest_result_paths reproduit six échecs code 1 puis code 0. Ciblé 13 tests en 845,743 s puis 68 tests en 1810,126 s codes 0 build/a312b-*.log. Deux fois six PASS 1167723d. Refus quick en 44460 ms et web en 4220 ms. Project Default a312b zéro diagnostic, empreintes vérifiées. 105 relevés build/a312b-samples.jsonl, 3,96 CPU, 2801573888 octets, 860196 Kio, limites instantanées inconnues. Huit XML Checkstyle racine 37/18 et foundation 2/1 par tentative, zéro erreur ou avertissement.
i312b qa_increment 19 h 58–19 h 59, 12 tests courts et témoin ANSI de 25 tests conformes. r312b qa_regression 19 h 59–20 h 02 confirme @ et + et la confidentialité mais reproduit encore un faux avertissement sur tests/warning/.test.tsx accepté par snapshot et le glob Vitest 4.1.12 avec dot true. Aucune écriture des lecteurs. Critère de distinction incomplet, reprise épuisée. Soumettre ce témoin à l’audit.
Ouverte.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

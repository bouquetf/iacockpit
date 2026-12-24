# Tâche 011

bf0c614 avec incrément sur story/026-build, 23 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B01. a311 fix_outillage 17 h 03–18 h 00. Modifications ci/evidence.py, ci/test_broker.py et ci/test_build.py. Avant erreur générique et listes vides, code 1 en 742,664 s. Après 10 tests en 746,336 s et 65 tests en 1810,816 s codes 0. build/a311-{avant,apres,suite}.log. Project Default a311 code 0 zéro diagnostic, empreintes vérifiées. SHA 51d40a44e630bb9284b3bdf88e82ab5b5d511530 refusé en 30944 ms avec gateway failed, consumers unknown, aucun paquet ni étape dépendante. 5c848fb7 six PASS. 57 mesures par runner, 3,70 CPU, 2452058112 octets, 860172 Kio au plus.
i311 qa_increment 18 h 00–18 h 01, 10 tests courts verts. r311 qa_regression 18 h 01–fin de revue favorable sur diagnostic et confidentialité, risque mineur de divergence des listes publiques. Aucune écriture des lecteurs. XML du cluster à revoir en validation. Pour le guide, hors graphe établi les consommateurs restent inconnus et les noms libres deviennent module- suivi de 16 caractères hexadécimaux du SHA-256 du chemin Gradle.
Destination task-011-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

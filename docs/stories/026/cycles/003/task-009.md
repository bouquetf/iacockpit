# Tâche 009

bf0c614 avec incrément sur story/026-build, 23 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B07. a309 story_realisation 14 h 57–15 h 54. Modifications ci/broker.py, ci/test_broker.py et ci/test_build.py. Avant code 1 en 277,860 s, diagnostic perdu. Après 610,756 s puis 11 tests en 607,882 s et 59 tests en 1763,609 s, tous code 0. build/a309-{before,after-final,suite}.log et a309-proofs.md. Inspection initiale a309, deux lignes inaccessibles corrigées avant fin de mission. Project Default a309b code 0 zéro diagnostic, empreintes vérifiées.
Perte d’agent, garde finale BLOCKED 4427 ms puis relance distincte réussie f4ba59ea5a0e7f2b8471af9943a157752bd8da43. Détection 0,066 et 0,015 s, 66 mesures par runner, maxima 3,98 CPU, 2599321600 octets, 860172 Kio.
i309 qa_increment 15 h 54–15 h 56, 10 tests courts sur doublures Git verts, double reprise. r309 qa_robustesse 15 h 56–fin de revue favorable sur reprise, confidentialité et garde finale. Aucune écriture des lecteurs. Panne persistante simulée, délai cumulé de fermeture non mesuré, XML et CI-3 à revoir en validation. Pour le guide, premier diagnostic et durée conservés, cleanup pending ou recovered distinct, publication refusée en cas d’incertitude, relance après nettoyage par une nouvelle tentative.
Destination task-009-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_lost_agent
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

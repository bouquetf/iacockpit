# Tâche 010

bf0c614 avec incrément sur story/026-build, 23 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B08. a310 story_realisation 15 h 57–16 h 55. Modifications ci/broker.py, ci/test_broker.py et ci/test_build.py. Avant Unexpected step et B FAILURE 7,725 s après A, code 1. Après Jenkins code 0 en 194,031 s, B à 9,922 s. Après résolution des sept diagnostics de tests a310, Project Default a310b code 0 zéro diagnostic, empreintes vérifiées. Ciblé 14 tests en 593,888 s, suite 63 tests en 1814,960 s, codes 0. build/a310-*.log et a310-proofs.md. A interrompue sans paquet après quick PASS, B sur agent2 en 7,841 s, six réponses uniques et six PASS, SHA c3f40f3d8e80e7f6d2e24eabd00999243b62e18d. Deux constructions simultanées, 50 et 51 mesures, 3,99 CPU, 2668978176 octets, 860168 Kio au plus.
i310 qa_increment 16 h 59–17 h 01, 13 tests courts sur doublures Git verts. r310 qa_robustesse 17 h 01–fin de revue favorable sur reprise, confidentialité et rejeu. Aucune écriture des lecteurs. Risque résiduel hors fenêtre au-delà de 60 s, XML du cluster à revoir en validation. Pour le guide, une nouvelle tentative vérifiée peut suivre une annulation sans attendre l’expiration de la session, sous réserve de confirmer l’arrêt et le nettoyage.
Destination task-010-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_lost_agent
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

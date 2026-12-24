# Tâche 006 — B04

author02606 story_realisation, 06 h 02–06 h 34, bf0c614 avec incrément. Seuls ci/test_build.py et ci/test_broker.py évoluent. Détecteur absent au premier essai, aucune fuite constatée. Les copies simultanées du SHA synthétique 8463aa64913a870b93c9259404c579177d662275 conservent les inventaires et verdicts après suppression ou déplacement des références. Marqueur privé distinct par espace, zéro divulgation dans 14 JSON et deux consoles. Empreintes des paquets recalculées et différentes. Aucune reproductibilité binaire garantie.

Preuves build/author02606-{versions,before,red,after,suite}.log. Python 3.13.7 Docker 29.9.2 Compose 5.6.1 image d8a2fb28. .\gradlew.bat --version code 0 après accès au cache, Gradle 9.9.4 JDK 25.0.5.1.

- python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_isolated_builds, 5 succès avant en 165,810 s puis 6 en 169,696 s. EvidenceTests.test_private_markers seul rouge puis vert.
- python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build, 50 tests en 1499,675 s code 0. Quotas 4 CPU, 8 Gio mémoire, 10 Gio temporaires vérifiés. 62 et 61 relevés, 3,81 et 3,84 cœurs, 2456670208 et 2458169344 octets mémoire, 860168 et 860164 Kio temporaires au maximum. Cadence de deux secondes plus interrogation, intervalle maximum 2,36 s. Pics instantanés inconnus. Le ciblé a mesuré 4,02 et 4,03 cœurs sur certaines fenêtres.
- inc02606 qa_increment et rev02606 qa_securite favorables, témoins contaminés refusés indépendamment. PyCharm ci26s zéro diagnostic sur 35 fichiers après correction d’un avertissement faible. Clôture task-006-done.md.

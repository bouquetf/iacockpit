# Tâche 008

bf0c614 avec incrément sur story/026-build, 23 décembre 2026 heures Paris. Modèles non exposés, aucune substitution. Java 25.0.5.1, Gradle 9.9.4 (notification native du lanceur), Python 3.13.7, Docker Linux image approuvée d8a2fb28. Commandes du critère de fin reproduites ci-dessous.

B06. a308 story_realisation 14 h 12–14 h 47, modifications ci/evidence.py, ci/test_broker.py et ci/test_build.py. Inspection initiale a308 sans dossier docs, trois références absentes. Nouvelle copie a308b avec cibles documentaires, 35 fichiers CI et profil vérifiés, zéro diagnostic Project Default dans build/validation/jenkins-live-inspect.
Avant 13 tests en 42,547 s, deux échecs et une erreur code 1. Après 14 tests en 1,234 s puis 56 tests en 1884,917 s code 0. Voir build/a308-{before,target,suite}.log. Jenkins refuse 96606c480252d50c9cf9fac305a2f16d5e886ccb et bloque les cinq étapes suivantes, puis six PASS pour caa3189b6cce5857426e2d85c20e67d244c6dab1. 71 relevés par runner, mémoire 2 740 621 312 octets, stockage 860 164 Kio. Quota 4 CPU vérifié, estimation par intervalle 3,97 et 4,01 sur lectures non simultanées, impossible de conclure sur un dépassement instantané.
i308 qa_increment 14 h 48–14 h 49, 11 tests courts verts, 70 138 octets ramenés à 138, double reprise et nouvelle tentative vérifiées. r308 qa_robustesse 14 h 49–14 h 51 favorable, confidentialité préservée. Aucune écriture des lecteurs. Résidu temporaire possible sur interruption hors dépassement, XML Checkstyle à revoir avant nettoyage en validation. Pour le guide, maximum inclusif 65 536 octets par JSON, indentation et saut de ligne compris. BLOCKED 0 ms report exceeds 64 KiB indique un refus technique, pas une durée réelle. Relance distincte possible.
Destination task-008-done.md. Pas d’exemple HTTP.
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build

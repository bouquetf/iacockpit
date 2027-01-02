# Tâche 004 · CA1–2

01 h 58–02 h 02 CET, story/036 a9f96ce, candidat e661fb9015d169b2486fcce0f22c63114e926b34b2027aa26f3053f16406fb7b. Contextes séparés a4 story_realisation, r4 qa_couverture et i4 qa_increment. Modèles et coûts non exposés. Le parent a lancé les commandes en série, i4 a contrôlé les preuves rapides. Aucun changement fonctionnel.

InstructionTest isole demande de 17 sans lecture, déclaration de 17 avec demande unique et seul manifeste lu, ordre inverse à 16 et maxItems réel. InstructionJourneyTest vérifie le refus 400 sans Git ni ligne puis la même tentative à 16, les 19 documents, 21 lectures au SHA retenu et la reprise avec un seul journal. InstructionRepository mutualise la construction Git, sans double du service ni abstraction supplémentaire. Oracles distincts de la construction, aucune assertion retirée. Rapide 36/36 en 22 s, parcours 2/2 en 56 s.

NFR-Q-001, compilation et style sans erreur nouvelle. NFR-Q-006, revue indépendante favorable. NFR-Q-009, ajout préventif, aucun défaut produit reproduit. Code et tests en anglais. Depuis la racine, JDK 25 via build/iac036/cycle2.ps1 fast puis targeted, préfixe .\gradlew.bat --offline --no-daemon --max-workers=2. Codes 0, tests exécutés sans échec, erreur ni omission, certaines tâches de préparation à jour.
- compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all, XML build/iac036/iac036-fast-d05f78e4/test
- :test --tests '*InstructionJourneyTest', XML build/iac036/iac036-targeted-c71bb8fe/test. PostgreSQL 17 jetable arrêté.

Clôture task-004-done.md sans exemple HTTP.

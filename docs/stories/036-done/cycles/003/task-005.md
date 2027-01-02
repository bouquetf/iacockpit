# Tâche 005 · CA1–2

02 h 02–02 h 06 CET, story/036 a9f96ce, candidat ebe32fe9c63d6a1215638d20937753f117c058c5b37d53b566fcbfc19a4b76cb. Contextes séparés a5 story_realisation, r5 qa_couverture et i5 qa_increment. Modèles et coûts non exposés. Le parent a lancé les commandes en série, i5 a contrôlé les preuves rapides. Aucun changement fonctionnel.

InstructionRepository expose deux opérations limitées sur le dépôt nu. ProfileTest compare les entrées ls-tree au même blob et chemin pour isoler le mode. Le catalogue réel accepte 100644 et 100755, refuse 120000, signale le rejet et poursuit la liste dans l’ordre. Le lecteur Git réel est conservé. Rôles séparés, même fabrique, aucune infrastructure superflue ou assertion affaiblie. Rapide 37/37 en 30 s, parcours 2/2 en 45 s.

NFR-Q-001, compilation et style sans erreur nouvelle. NFR-Q-006, revue indépendante favorable. NFR-Q-009, ajout préventif, aucun défaut produit reproduit. Code et tests en anglais. Depuis la racine, JDK 25 via build/iac036/cycle2.ps1 fast puis targeted, préfixe .\gradlew.bat --offline --no-daemon --max-workers=2. Codes 0, tests exécutés sans échec, erreur ni omission, certaines tâches de préparation à jour.
- compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all, XML build/iac036/iac036-fast-1b1cc074/test
- :test --tests '*InstructionJourneyTest', XML build/iac036/iac036-targeted-ab3454fd/test. PostgreSQL 17 jetable arrêté.

Clôture task-005-done.md sans exemple HTTP.

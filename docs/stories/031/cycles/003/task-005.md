# 005 · B03 résolu sur le périmètre ciblé

23 décembre 2026, story/031-gateway bf0c614 avec incrément local. a031c5 (fix_backend) de 15 h 02 à 15 h 15 environ. i031c5 (qa_increment) puis r031c5 (qa_statique), avis indépendants favorables vers 15 h 15–18 selon le parent. Modèles non relevés.

Le seul changement est la source de paramètres de src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java. MethodSource sépare les paramètres du test et référence directement les constantes LinkRace. Ordre, synchronisation et assertions inchangés. Les cinq invocations vérifiées couvrent création et retrait pour BOTH_READ et BEFORE_LINK_LOOKUP, retrait pour BEFORE_PROJECT_CHECK. Aucun effet fonctionnel ajouté.

Pièces locales build/validation/031-003-5, voir evidence.md, delta.diff, commands.txt, idea-commands.txt et after-tests/commands.txt pour les commandes, durées et codes. SHA-256 du fichier appliqué et testé E1136B1346AD945F8FB50ACAE2B16E6A80D07780ACF48C0D663E7186BF0871E0. Gradle 9.9.4 et Temurin 25.0.5.1, PostgreSQL 17 jetable. Avant et après, compilation, Checkstyle, verifyModules, typage, ESLint, test ciblé et build code 0. 48 succès ciblés inclus dans 135 au build, sans erreur, échec ni omission. Avertissement externe d’accès natif du wrapper. git diff --check ciblé code 0.

IDEA 2026.3.2, import Gradle natif, profil de HEAD d8c46b48. B03 passe de 1 à 0. Recompte du coordinateur dans native/unused.xml puis after/unused.xml. Quatre autres avertissements unused persistent aux lignes 126, 129, 445 et 781, à prendre en compte dans 004. Les exports périmés et sans couverture sont exclus. Relectures favorables sur les XML et le diff. Empreinte du prompt conforme au plan, pas d’exemple HTTP, destination libre. Clôture sous task-005-done.md.

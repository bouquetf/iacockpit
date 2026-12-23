# Tâche 001, cycle 001

Base 8661456 le 22 décembre 2026. Auteurs a030001 dès 15 h 58, contrôleurs i030001 dès 16 h 04 et relecteurs r030001 dès 16 h 06 en contextes vierges distincts. Modèle non relevé. Rôles et budgets dans missions.json. Aucun autre produit modifié.

Avant, :foundation:compileJava échouait (1). Extraction sans changement de contenu des fichiers Actor.java et ActorProvider.java de core/identity dans foundation. Modifications build.gradle.kts, settings.gradle.kts, foundation/build.gradle.kts, gradle/{verify-modules,cycle.init,invalid-conventions.init}.gradle.kts, tools/verify_modules.py, .dockerignore, Dockerfile et compose.yaml. Port par défaut inchangé.

Java 21.0.13.1, Gradle 9.9.4, Node 22.20.0. .\gradlew.bat projects compileJava compileTestJava checkstyleMain checkstyleTest quarkusBuild code 0 en 59 s puis 39 s en contrôle indépendant (16/23 à jour). Checkstyle zéro anomalie, 57 fichiers. verifyModules code 0, avec -I gradle/cycle.init.gradle.kts puis -I gradle/invalid-conventions.init.gradle.kts code 1 attendu. python tools/verify_modules.py out/reference avec et sans --self-test code 0, OpenAPI et huit fichiers identiques. Dérives CSS, migration et contrat détectées sur copies. Recette Java et Compose en audit.

git diff --check code 0. Relecture indépendante et décision à 16:07:23.

Avis favorable. Contrats et fournisseur séparés dans les JAR, conventions mutualisées, pas de test affaibli. Rapports Checkstyle antérieurs au dernier changement du vérificateur Gradle, paquet postérieur. Refaire le build complet.

Clôture locale du prompt en task-001-done.md.

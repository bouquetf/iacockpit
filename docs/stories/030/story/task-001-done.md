# Tâche #001 - Story #030 — Extraire les contrats d’identité avec leurs contrôles de build

## Objectif et contexte
Premier incrément vertical autonome sur #001 intégrée. Lire ../story.md, ../qualite.md, ../conception.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md, anglais pour code, tests, commentaires et commits. Aucun commit ni renommage par l’auteur.

## Prompt
Extraire Actor et ActorProvider dans :foundation en conservant les packages, LocalActorProvider reste dans Quarkus. Mutualiser les conventions, préserver les commandes et sorties racine, garantir un build propre npm et les chemins Docker. Vérifier les conventions et l’absence de cycles par contrôle automatisé avec cas négatif reproductible. Créer tools/verify_modules.py pour comparer OpenAPI JSON et migrations et ressources web empaquetées avec out/reference/{openapi,app} produit avant changement, tester un écart sur copie. Documenter la génération du témoin. Prévoir port Compose paramétrable par défaut inchangé pour G-1. Aucun changement métier ni migration.

## Fichiers autorisés
build.gradle.kts, settings.gradle.kts, foundation, src/main/java/org/jaalon/iacockpit/core/identity/Actor.java, src/main/java/org/jaalon/iacockpit/core/identity/ActorProvider.java, gradle, tools/verify_modules.py, .dockerignore, compose.yaml, Dockerfile

## Critère de fin — tests verts
.\\gradlew.bat projects compileJava compileTestJava checkstyleMain checkstyleTest quarkusBuild avec JDK 21 et Node 22.20, puis python tools/verify_modules.py out/reference. Vérifier aussi les conventions du sous-projet.
Aucun test supprimé ou désactivé. Recette complète selon qualite.md en validation. Transmettre commandes, limites et effets à story-docs. Le parent renomme en task-001-done.md après contrôles et revue.

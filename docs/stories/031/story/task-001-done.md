# Tâche #001 — Story #031 — Isoler les politiques, les révisions et le contrat projet

- Responsable: story_realisation
- Relecture: qa_securite
- Dépend de: aucune

## Objectif et contexte

Isoler les politiques, les révisions et le contrat projet. Lire ../story.md, ../conception.md, ../qualite.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Documents utilisateurs en français. Préserver les travaux existants. Aucun commit ni renommage par l’auteur.

## Prompt

C1, C2 et contrôle partagé de révision C3. Extraire :gateway → :foundation, appliquer les décisions de conception.md. Intégrer le port ProjectReferences aux actions et l’adaptateur au serveur. Résoudre toutes les routes et alias avant contrôle, protéger aussi le rejeu sans changer les contrats publics. Conserver les protections de concurrence. Ajouter tests de frontière, refus, alias, révision, limites et panne. Aucun événement ou migration dans cette tâche. Préparer une simulation de panne interne au test sans interrupteur public.

## Fichiers autorisés

settings.gradle.kts, build.gradle.kts, foundation/**, gateway/**, src/main/java/**, src/test/** et tests d’architecture dans tools/ si nécessaire. Aucune modification du client, de la CI ni du schéma.

## Critère de fin — tests verts

Avec QUARKUS_HTTP_TEST_PORT=0, .\gradlew.bat build --console plain puis npm.cmd --prefix web run test. Vérifier la sonde GW-01 et GW-02 côté serveur, absence de cycles, zéro contournement et compatibilité OpenAPI.

Conserver tous les contrôles existants. Produire preuves, durées, commandes, codes et limites. Sonde des seuils concernés sur données synthétiques, sans accès aux services personnels. Recette complète et inspection selon qualite.md à la validation. Le parent vérifie puis renomme après revue indépendante.

## Documentation

Transmettre les commandes, les effets visibles et la reprise pour le guide de livraison. Ne pas publier de guide avant validation.

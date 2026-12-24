# Tâche #001 — Story #026 — Préparer le runner hors ligne et ses contrôles

- Responsable: fix_outillage
- Relecture: qa_architecture
- Dépend de: aucune

## Objectif et contexte

Préparer le runner hors ligne et ses contrôles. Lire ../story.md, ../conception.md, ../qualite.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Documents utilisateurs en français. Préserver les travaux existants. Aucun commit ni renommage par l’auteur.

## Prompt

C1, C2, C3 et C6. Créer sous ci/runner la préparation reproductible d’une image Docker de confiance depuis une référence explicitement approuvée, distincte du candidat. Verrouiller outils et dépendances, acquisition séparée, Java 25, Node 22.20, PostgreSQL 17 externe privé. Prévoir commandes fixes par étape (contrôles rapides, tests Java et Flyway, Vitest, contrat, build complet, vérification du paquet), témoin de rupture et zéro accès Internet pendant les contrôles. Vérifier la chaîne du wrapper. Comparer intégralement deux arbres client hors Git depuis le serveur isolé, sans superposition. Documenter l’interface d’exécution pour le courtier et fournir un test réel sur source bf0c614 sans .git. Aucun changement de Jenkins dans cette tâche.

## Fichiers autorisés

ci/runner/**, ci/test_runner.py et ci/README.md uniquement. Sorties locales ignorées. Aucune modification du code soumis, du cluster permanent ni de l’observateur.

## Critère de fin — tests verts

python -B -m unittest ci.test_runner ci.test_ci puis sonde Docker hors ligne sur pile temporaire incluant contrôle du contrat. Vérifier détection des ajouts, retraits, modifications et dépendance manquante. Rapporter l’image, ses empreintes, les licences et coûts.

Conserver tous les contrôles existants. Produire preuves, durées, commandes, codes et limites. Sonde des seuils concernés sur données synthétiques, sans accès aux services personnels. Recette complète et inspection selon qualite.md à la validation. Le parent vérifie puis renomme après revue indépendante.

## Documentation

Transmettre les commandes, les effets visibles et la reprise pour le guide de livraison. Ne pas publier de guide avant validation.

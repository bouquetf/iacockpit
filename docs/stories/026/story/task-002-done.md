# Tâche #002 — Story #026 — Piloter les builds jetables depuis Jenkins

- Responsable: story_realisation
- Relecture: qa_securite
- Dépend de: #001

## Objectif et contexte

Piloter les builds jetables depuis Jenkins. Lire ../story.md, ../conception.md, ../qualite.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Documents utilisateurs en français. Préserver les travaux existants. Aucun commit ni renommage par l’auteur.

## Prompt

C1 à C6. Implémenter le courtier borné et les boîtes par agent, le pipeline de confiance et la collecte selon conception.md. Conserver l’admission et la consultation 025. Relier demande active et registre avant toute exécution. Piloter le runner 001, figer le SHA, vérifier et archiver les preuves, assurer la reprise et le nettoyage. Documenter installation, diagnostic, retour arrière et dépendances. Aucun second ordonnanceur, aucun déploiement.

## Fichiers autorisés

ci/** uniquement, hors secrets et configurations de poste. Aucune intervention sur le cluster permanent.

## Critère de fin — tests verts

python -B -m unittest ci.test_ci ci.test_runner et tests du courtier, puis python -B -m unittest ci.test_cluster sur pile jetable. Vérifier CI-1 à CI-3, deux builds réels, témoins négatifs, panne, nettoyage et empreintes.

Conserver tous les contrôles existants. Produire preuves, durées, commandes, codes et limites. Sonde des seuils concernés sur données synthétiques, sans accès aux services personnels. Recette complète et inspection selon qualite.md à la validation. Le parent vérifie puis renomme après revue indépendante.

## Documentation

Transmettre les commandes, les effets visibles et la reprise pour le guide de livraison. Ne pas publier de guide avant validation.

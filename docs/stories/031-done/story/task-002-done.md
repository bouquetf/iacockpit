# Tâche #002 — Story #031 — Valider atomiquement les mutations et leurs événements

- Responsable: fix_backend
- Relecture: qa_robustesse
- Dépend de: #001

## Objectif et contexte

Valider atomiquement les mutations et leurs événements. Lire ../story.md, ../conception.md, ../qualite.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Documents utilisateurs en français. Préserver les travaux existants. Aucun commit ni renommage par l’auteur.

## Prompt

C2 et C3. Implémenter la migration additive V1.4.0 et la persistance transactionnelle avec contrôle des révisions, résultat, audit et événement. Préserver le rejeu, la compatibilité des clés et les modifications sans effet. Tester panne avant commit et concurrence inter-alias. Couvrir le parcours client en panne réelle via environnement E2E dédié sans route publique de simulation.

## Fichiers autorisés

src/main/**, src/test/**, web/tests/**, web/scripts/validate-ui.ps1, web/playwright.config.ts et configurations de test uniquement. Aucun ajout de fonctionnalité UI.

## Critère de fin — tests verts

Avec QUARKUS_HTTP_TEST_PORT=0, .\gradlew.bat build --console plain puis powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 sur pile jetable. Prouver GW-02 et CONC-01, dix répétitions par état de base, rejeu et rollback.

Conserver tous les contrôles existants. Produire preuves, durées, commandes, codes et limites. Sonde des seuils concernés sur données synthétiques, sans accès aux services personnels. Recette complète et inspection selon qualite.md à la validation. Le parent vérifie puis renomme après revue indépendante.

## Documentation

Transmettre les commandes, les effets visibles et la reprise pour le guide de livraison. Ne pas publier de guide avant validation.

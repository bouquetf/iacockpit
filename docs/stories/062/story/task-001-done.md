# Tâche #001 — Story #062 — Suivre en direct les stories et le projet

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1

## Prompt
Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

Réaliser le parcours complet des critères C1 à C6 dans leur ordre, y compris les refus et les états absents. Préserver les contrats existants. Ajouter des tests automatisés positifs et négatifs aux frontières et un scénario reproductible de bout en bout sur environnement jetable. Ne jamais utiliser les services personnels.

Fichiers concernés uniquement pour ce périmètre — workspace, gateway, src, web/src, web/tests, web/openapi, web/scripts, tools, build.gradle.kts, gradle, compose.yaml, infrastructure.

## Critère de fin — tests verts
Rejouer deux stories dont une bloquée, plan modifié, GO puis fusion, relance et URL périmée, désordre et reprise. Chronométrer la fraîcheur. Vérifier dénominateurs, révocation, annonce unique, absence de doublon et de livraison.
Exécuter les contrôles rapides .\gradlew.bat --offline checkstyleMain test --tests "*Tracking*" puis npm.cmd --prefix web run check, npm.cmd --prefix web run lint, npm.cmd --prefix web test -- Tracking et python -B tools/workflow.py --story 062. Exiger code zéro sans test désactivé. L’intégration isolée suit la relecture. Fournir chemins des preuves et limites au coordinateur, seul responsable du renommage après revue et tests verts.

- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-S-007 NFR-C-006

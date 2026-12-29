# Tâche #001 - Story #039 - Créer et relire des brouillons par API

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais, JDK 25. Aucun commit ni publication. Préserver les travaux existants.
Réaliser C1 à C3 de bout en bout selon la conception. Ajouter migration, validation, persistance, passerelle, tests et client régénéré. Ne modifier que les éléments nécessaires dans settings.gradle.kts, build.gradle.kts, modeling, gateway, src, infrastructure, workspace, foundation, web/src/generated, tools, config.

## Critère de fin - tests verts
C1. Créer et relire le brouillon nommé, comparer les identifiants en JSONB, vérifier le refus interprojet et le rejeu sans doublon.
C2. Tester les quatre genres, les choix et le caractère obligatoire. Vérifier les erreurs par propriété pour noms dupliqués et options incompatibles.
C3. Utiliser deux types inconnus en E2E API sans reconstruction, vérifier que les données actives restent intactes.
Exécuter le wrapper Gradle JDK 25 avec compileJava compileTestJava checkstyleMain checkstyleTest verifyModules test, PostgreSQL jetable, contrôle OpenAPI et client généré, npm run check et npm run lint depuis web.

Fournir commandes, codes, résultats, effets visibles et limites pour story-docs.

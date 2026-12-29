# Tâche #003 - Story #039 - Valider la mise à niveau vers Flyway 1.6.0

## Objectif

C1 et intégrité des données historiques de C3. Une erreur initializationError dans le XML. Après les données historiques 1.3.0, Flyway applique trois migrations. La ligne 81 en attend deux et la ligne 82 encore 1.5.0. Cet arrêt avant les trois tests hérités empêche de conclure sur leur résultat malgré zéro test ignoré.

## Contexte

- NFR: NFR-R-001 NFR-Q-009
- [Story 039](../story.md), [fiche B02](../validation/20261229-121449-7700bd5/B02.md), [qualité](../qualite.md)
- Constats : B02
- Dépend de : Aucune
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse

## Prompt

Lire AGENTS.md et CONTRIBUTING.md. Confirmer la cause sur le candidat courant, limiter les changements aux tests en anglais, préserver les travaux existants. Aucun commit ni publication. Si un défaut produit apparaît, le documenter séparément.

### Fichiers concernés

Sous src/test/java/org/jaalon/iacockpit, gateway/UpgradedMutationTest.java:62–91 et gateway/MutationAssertions.java:63–126.

### Signatures / Structures

Conserver upgradeExistingDatabase() throws SQLException. Utiliser le profil Upgrade et son schéma éphémère.

### Tests à implémenter

Depuis le schéma isolé 1.3.0 avec action et clé historiques, vérifier trois migrations et la cible 1.6.0. Contrôler la présence de model_drafts avec document JSONB et l’absence de brouillon créé par migration.

Préserver les assertions sur les anciennes données et événements. Confirmer l’exécution des trois tests hérités, notamment conflit et annulation. Une migration manquante ou une donnée ancienne altérée doit faire échouer le test.

### Critère de fin - tests verts

Depuis la racine isolée sous JDK 25 avec PostgreSQL jetable et dépendances web installées selon le cycle 001, exécuter `.\gradlew.bat --offline --no-build-cache -x installWeb test --tests '*UpgradedMutationTest'`. Vérifier les XML, les cas négatifs et la réussite des suites ciblées. Partager le résultat, les compteurs et les limites avec qa_robustesse. Pour la clôture du lot, exiger une finale autorisée `.\gradlew.bat --offline --no-build-cache --rerun-tasks -x installWeb build` verte, sans omission ni assertion affaiblie. Aucune clôture pendant la planification.

### Documentation

Joindre les preuves au reçu de validation et signaler au responsable du guide 039 tout changement visible. Aucun changement de comportement prévu.

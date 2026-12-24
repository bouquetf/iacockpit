# Tâche #007 - Story #031 : Vérifier la création et le nettoyage du schéma de migration

## Objectif
Qualifier les deux SqlSourceToSinkFlow sur DROP et CREATE. Vérifier le ciblage du schéma synthétique sans présumer une injection.

## Contexte
- Story #031 : [C3](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md)
- Dépend de : Aucune
- Constats : B05
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Fiche : [B05](../validation/2026-12-23-1454-bf0c614/B05.md)
- Prérequis externe : inspection ciblée sur modèle complet, indépendante de la clôture de B02.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Aucun commit ni publication ici.

Avant toute modification, caractériser le constat sur une copie isolée de 031 identique à bf0c614 avec son incrément local. Rapprocher les lignes target=True de `build/validation/031-002-b02/findings.csv` des XML de `final/rest/` sous ce même dossier. Comparer avec Inspect Code dans IDEA 2026.3.2, profil Project Default de HEAD, modules Gradle synchronisés et indexation terminée. Exécuter la sonde ci-dessous sur l’état initial. Si le modèle seul lève le diagnostic, remettre les preuves sans changement. Si la couverture manque, garder la tâche ouverte. Si le diagnostic persiste, limiter toute correction autorisée aux tests indiqués. Préserver produit, API, CI, profil et sévérités.

### Fichiers concernés
Sous `src/test/java/org/jaalon/iacockpit/` uniquement.

| Fichier | Action | Description |
|---|---|---|
| gateway/UpgradedMutationTest.java | Caractériser puis adapter si confirmé et mandaté | 26 à 60, profil et cycle de vie du schéma |

### Signatures / Structures
Suivre `Upgrade.getConfigOverrides()`, `test.upgrade.schema`, `search_path`, `upgradeExistingDatabase()` et `dropUpgradeSchema()`. Exiger une correspondance complète avec `upgrade_[a-f0-9]{32}` avant création. Lier le nettoyage au même identifiant validé et au succès du CREATE via `schemaCreated`. L’injection CDI ligne 37 relève du contrôle global B02.

### Tests à implémenter
Caractériser les échecs avec une sonde isolée et un double JDBC. Un nom invalide doit échouer avant toute écriture. Simuler un CREATE refusé, appeler le nettoyage et vérifier zéro DROP. Sur PostgreSQL jetable, contrôler le schéma courant, le passage de V1.3.0 à V1.4.0 en une migration, la réponse historic et l’action Historic à révision 7, zéro événement initial. Vérifier dix courses héritées sur base migrée et dix sur base vide au build, chacune avec 200, 412 et ETag 8, un résultat réussi, un audit, un événement, rejeu sans doublon et panne sans écriture partielle. Sur une même base jetable maintenue pour le contrôle externe, comparer avant et après le catalogue des schémas et un marqueur indépendant de valeur 31. Exiger zéro schéma d’essai résiduel et marqueur intact.

### Critère de fin - tests verts (obligatoire)
1. À la racine isolée sous PowerShell, vérifier `git rev-parse HEAD` et `.\gradlew.bat --version` (Gradle 9.9.4, JVM 25). Utiliser Docker et PostgreSQL 17 jetables dédiés, sans connexion au poste. Définir `$env:QUARKUS_HTTP_TEST_PORT='0'` et `$env:QUARKUS_DATASOURCE_DEVSERVICES_IMAGE_NAME='postgres:17'`.
2. Lancer `.\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --console plain`, `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`.
3. Lancer `.\gradlew.bat test --tests '*UpgradedMutationTest' --console plain`, conserver les XML ciblés avant `.\gradlew.bat build --console plain`, puis répéter la même inspection ciblée. Rejouer sur tout état modifié.
4. Exiger les codes 0, les invocations attendues, zéro erreur ou avertissement ciblé, faibles inclus. Aucune omission, régression, suppression ou désactivation de test ou d’assertion. Vérifier la couverture nominative et la fin d’analyse. Un export vide sans preuve ne suffit pas.
5. Le coordinateur seul renomme en `task-007-done.md` après validation des critères et revue indépendante. Le contrôle global B02 reste distinct.

### Documentation
Transmettre à qa_statique et au responsable de B02 le SHA, les empreintes des fichiers et du profil, versions, commandes, durées, codes, XML expurgés, compteurs avant et après et limites. Conserver l’audit intact. Après GO, transmettre à story-docs le résultat vérifié et sa portée. La migration conserve les données synthétiques historiques. La comparaison SQL ne prouve pas un rejeu HTTP historique.

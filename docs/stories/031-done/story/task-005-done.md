# Tâche #005 - Story #031 : Vérifier les cinq courses de liaison

## Objectif
Qualifier le signalement unused de LinkRace. JUnit peut consommer les constantes indirectement via les chaînes de CsvSource.

## Contexte
- Story #031 : [C3](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md)
- Dépend de : Aucune
- Constats : B03
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Fiche : [B03](../validation/2026-12-23-1454-bf0c614/B03.md)
- Prérequis externe : inspection ciblée sur modèle complet, indépendante de la clôture de B02.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Aucun commit ni publication ici.

Avant toute modification, caractériser le constat sur une copie isolée de 031 identique à bf0c614 avec son incrément local. Rapprocher les lignes target=True de `build/validation/031-002-b02/findings.csv` des XML de `final/rest/` sous ce même dossier. Comparer avec Inspect Code dans IDEA 2026.3.2, profil Project Default de HEAD, modules Gradle synchronisés et indexation terminée. Exécuter la sonde ci-dessous sur l’état initial. Si le modèle seul lève le diagnostic, remettre les preuves sans changement. Si la couverture manque, garder la tâche ouverte. Si le diagnostic persiste, limiter toute correction autorisée aux tests indiqués. Préserver produit, API, CI, profil et sévérités.

### Fichiers concernés
Sous `src/test/java/org/jaalon/iacockpit/` uniquement.

| Fichier | Action | Description |
|---|---|---|
| action/ActionResourceTest.java | Caractériser puis adapter si confirmé et mandaté | 131 à 135, énumération et source des arguments |

### Signatures / Structures
Lire `concurrentCommandsOnSameLinkCommitOnce(boolean remove, LinkRace race)`. Préserver le paramétrage JUnit et la synchronisation. Si le signalement persiste, envisager une source typée dans le périmètre autorisé. Signaler au parent tout besoin de dépasser ces lignes.

### Tests à implémenter
Identifier cinq invocations distinctes dans les rapports. Pour BOTH_READ et BEFORE_LINK_LOOKUP, exercer création puis retrait. Pour BEFORE_PROJECT_CHECK, exercer le retrait seul. Vérifier un seul 204, un 412 avec le même ETag, une seule incrémentation et la victoire de la seconde commande dans les deux modes ordonnés. Le rejeu du gagnant rend 204 sans doublon. Une commande neuve répétée donne 409 à la création ou 404 au retrait. Contrôler liens, projet principal et audit.

### Critère de fin - tests verts (obligatoire)
1. À la racine isolée sous PowerShell, vérifier `git rev-parse HEAD` et `.\gradlew.bat --version` (Gradle 9.9.4, JVM 25). Utiliser Docker et PostgreSQL 17 jetables dédiés, sans connexion au poste. Définir `$env:QUARKUS_HTTP_TEST_PORT='0'` et `$env:QUARKUS_DATASOURCE_DEVSERVICES_IMAGE_NAME='postgres:17'`.
2. Lancer `.\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --console plain`, `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`.
3. Lancer `.\gradlew.bat test --tests '*ActionResourceTest' --console plain`, conserver les XML ciblés avant `.\gradlew.bat build --console plain`, puis répéter la même inspection ciblée. Rejouer sur tout état modifié.
4. Exiger les codes 0, les invocations attendues, zéro erreur ou avertissement ciblé, faibles inclus. Aucune omission, régression, suppression ou désactivation de test ou d’assertion. Vérifier la couverture nominative et la fin d’analyse. Un export vide sans preuve ne suffit pas.
5. Le coordinateur seul renomme en `task-005-done.md` après validation des critères et revue indépendante. Le contrôle global B02 reste distinct.

### Documentation
Transmettre à qa_statique et au responsable de B02 le SHA, les empreintes des fichiers et du profil, versions, commandes, durées, codes, XML expurgés, compteurs avant et après et limites. Conserver l’audit intact. Après GO, transmettre à story-docs le résultat vérifié et sa portée. Une seule commande concurrente modifie le lien. La sonde concerne les alias locaux.

# Tâche #006 - Story #031 : Vérifier les résultats constants des sondes de passerelle

## Objectif
Qualifier séparément deux ConstantValue et un SameReturnValue. Une valeur prévisible dans une sonde ne démontre aucune défaillance métier.

## Contexte
- Story #031 : [C1 à C3](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md)
- Dépend de : Aucune
- Constats : B04
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Fiche : [B04](../validation/2026-12-23-1454-bf0c614/B04.md)
- Prérequis externe : inspection ciblée sur modèle complet, indépendante de la clôture de B02.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Aucun commit ni publication ici.

Avant toute modification, caractériser le constat sur une copie isolée de 031 identique à bf0c614 avec son incrément local. Rapprocher les lignes target=True de `build/validation/031-002-b02/findings.csv` des XML de `final/rest/` sous ce même dossier. Comparer avec Inspect Code dans IDEA 2026.3.2, profil Project Default de HEAD, modules Gradle synchronisés et indexation terminée. Exécuter la sonde ci-dessous sur l’état initial. Si le modèle seul lève le diagnostic, remettre les preuves sans changement. Si la couverture manque, garder la tâche ouverte. Si le diagnostic persiste, limiter toute correction autorisée aux tests indiqués. Préserver produit, API, CI, profil et sévérités.

### Fichiers concernés
Sous `src/test/java/org/jaalon/iacockpit/` uniquement.

| Fichier | Action | Description |
|---|---|---|
| gateway/GatewayPolicyTest.java | Caractériser puis adapter si confirmé et mandaté | 59, révision absente |
| gateway/GatewayBoundaryTest.java | Caractériser puis adapter si confirmé et mandaté | 38, compatibilité du port |
| gateway/GatewayTestResource.java | Caractériser puis adapter si confirmé et mandaté | 14, réponse de la route de test |

### Signatures / Structures
Examiner `GatewayPolicy.matches(Revision expected, Revision current)`, `ProjectReferences.class.isAssignableFrom(ProjectService.class)` et `String test()` qui appelle `gateway.collection("projects", "read")`. Préserver le chemin interne et le contrôle avant réponse.

### Tests à implémenter
Vérifier que deux révisions Long.MAX_VALUE concordent, que 0 face au maximum et null sont refusés et que la construction à -1 échoue. Contrôler que ProjectService satisfait ProjectReferences et qu’un type incompatible comme ActionService échoue au même contrôle. Préserver les interdictions de dépendances directes. Avec GatewayTest, vérifier GET `/test/gateway` autorisé (200, corps `ok`) et refusé (403 sans succès). Vérifier aussi les 503 vides en panne sans contournement. Si nécessaire et autorisé, paramétrer les entrées des sondes en conservant chaque oracle.

### Critère de fin - tests verts (obligatoire)
1. À la racine isolée sous PowerShell, vérifier `git rev-parse HEAD` et `.\gradlew.bat --version` (Gradle 9.9.4, JVM 25). Utiliser Docker et PostgreSQL 17 jetables dédiés, sans connexion au poste. Définir `$env:QUARKUS_HTTP_TEST_PORT='0'` et `$env:QUARKUS_DATASOURCE_DEVSERVICES_IMAGE_NAME='postgres:17'`.
2. Lancer `.\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --console plain`, `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`.
3. Lancer `.\gradlew.bat test --tests '*Gateway*Test' --console plain`, conserver les XML ciblés avant `.\gradlew.bat build --console plain`, puis répéter la même inspection ciblée. Rejouer sur tout état modifié.
4. Exiger les codes 0, les invocations attendues, zéro erreur ou avertissement ciblé, faibles inclus. Aucune omission, régression, suppression ou désactivation de test ou d’assertion. Vérifier la couverture nominative et la fin d’analyse. Un export vide sans preuve ne suffit pas.
5. Le coordinateur seul renomme en `task-006-done.md` après validation des critères et revue indépendante. Le contrôle global B02 reste distinct.

### Documentation
Transmettre à qa_statique et au responsable de B02 le SHA, les empreintes des fichiers et du profil, versions, commandes, durées, codes, XML expurgés, compteurs avant et après et limites. Conserver l’audit intact. Après GO, transmettre à story-docs le résultat vérifié et sa portée. Les refus et la comparaison de révisions sont préservés. La route de sonde reste réservée aux tests.

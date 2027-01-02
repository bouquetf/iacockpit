# Tâche #002 - Story #036 : Vérifier le conflit entre deux préparations simultanées divergentes

## Objectif

Prouver que la première préparation validée fixe l’ordre des références pour la tentative. L’autre demande doit échouer avec un conflit 409, sans écrasement ni doublon.

## Contexte

- NFR: NFR-R-003
- Story #036 : [CA3](../story.md), [exigence de concurrence](../../../specification/exigences-non-fonctionnelles.md#nfr-r-003)
- Fiche : [B01](../validation/20261230-0020-a9f96ce/B01.md), [audit](../validation/20261230-0020-a9f96ce/index.md) du candidat cb89bf69 sur a9f96ce
- Constats : B01
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Aligné sur : [tâche 001](task-001-done.md), [conception](../conception.md), [protocole](../non-fonctionnel.md) et [matrice](../qualite.md)

## Prompt

Le parcours couvre le conflit séquentiel et deux demandes simultanées identiques. Ajouter la preuve manquante sans présumer un défaut produit. Réserver le test partagé à un seul auteur à la fois, dans l’ordre 002 puis 003. Lire et appliquer AGENTS.md et CONTRIBUTING.md. Utiliser JDK 25 et écrire code, commentaires, tests et messages de commit en anglais. Aucune écriture Git dans le projet ni publication. Si le test révèle un défaut, restituer la reproduction au coordinateur avant d’élargir le périmètre.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/test/java/org/jaalon/iacockpit/project/InstructionJourneyTest.java` | Modifier | Étendre le parcours Quarkus à partir de `prepareConcurrently` et de `count`. |
| `workspace/src/main/java/org/jaalon/iacockpit/project/InstructionService.java` | Lire | Vérifier le verrou de projet et la comparaison ordonnée du journal. |

### Signatures / Structures

Appeler le service CDI transactionnel via `Context prepare(UUID projectId, UUID attemptId, String step, List<String> references)`, `Journal journal(UUID projectId, UUID attemptId)` et `Context resume(UUID projectId, UUID attemptId)`. Associer chaque résultat à sa propre liste de références.

### Tests à implémenter

1. Conserver les assertions séquentielles et l’idempotence du double appel identique. Avec le profil B approuvé et l’acteur autorisé, relever `count(project)` et générer un UUID de tentative inédit.
2. Soumettre les deux appels avant d’attendre leurs résultats. Utiliser deux fils et transactions distincts, une `CyclicBarrier(2)` avant le service et les attentes bornées existantes. Même projet, même tentative, étape `"proposal"`, listes `REQUEST` et `REQUEST.reversed()`. Fermer l’exécuteur même en échec.
3. Exiger exactement un contexte et une `WebApplicationException` de statut 409, quel que soit le gagnant. Toute autre erreur ou expiration échoue. Vérifier la révision B et l’ordre des références et des documents du gagnant selon son entrée.
4. Depuis de nouvelles transactions, comparer le journal au journal gagnant et la reprise au contexte gagnant intégral. Exiger exactement une ligne supplémentaire avant et après reprise, sans marqueur privé. Tenir compte de cette seule ligne dans le décompte final sans affaiblir les contrôles d’accès.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, uniquement dans l’environnement isolé iac036 fourni par le coordinateur, données fictives, dépôt Git temporaire, PostgreSQL 17 jetable, boucle locale et ports dynamiques exclusivement, Dev Services désactivé. Exécuter `.\gradlew.bat --offline --no-daemon --max-workers=2 :test --tests '*InstructionJourneyTest'`.
2. Exiger le code 0, le parcours exécuté dans le XML JUnit sans échec, erreur ni omission, zéro divergence ou fuite, aucun test supprimé ou désactivé. Vérifier l’arrêt de la base avec le coordinateur.
3. Joindre l’empreinte testée, les résultats des deux appels, les contrôles du journal et de reprise et l’avis indépendant de qa_robustesse. Seul le coordinateur renomme en `task-002-done.md` après validation.

### Documentation

Dans le reçu pour story-docs sur GO, décrire la conservation de la demande gagnante et le refus d’une permutation concurrente. Le test porte sur le service Java, sans nouvelle route HTTP. Conserver l’audit intact.

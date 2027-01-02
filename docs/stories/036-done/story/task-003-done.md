# Tâche #003 - Story #036 : Vérifier la reprise après rétablissement du dépôt

## Objectif

Prouver qu’une panne temporaire de Git préserve la trace et qu’une fois le dépôt rétabli, la même tentative retrouve la procédure initiale au SHA A malgré le passage à B.

## Contexte

- NFR: NFR-R-004
- Story #036 : [CA3](../story.md), [exigence de reprise](../../../specification/exigences-non-fonctionnelles.md#nfr-r-004)
- Fiche : [B02](../validation/20261230-0020-a9f96ce/B02.md), [audit](../validation/20261230-0020-a9f96ce/index.md) du candidat cb89bf69 sur a9f96ce
- Constats : B02
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Aligné sur : [tâche 001](task-001-done.md), [conception](../conception.md), [protocole](../non-fonctionnel.md) et [matrice](../qualite.md)

## Prompt

Le parcours actuel s’arrête sans vérifier le retour du dépôt. Ajouter cette preuve sans présumer un défaut produit. Réserver le test partagé à un seul auteur à la fois, dans l’ordre 002 puis 003. Lire et appliquer AGENTS.md et CONTRIBUTING.md. Utiliser JDK 25 et écrire code, commentaires, tests et messages de commit en anglais. Aucune écriture Git dans le projet ni publication. Si le test révèle un défaut, restituer la reproduction au coordinateur avant d’élargir le périmètre.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/test/java/org/jaalon/iacockpit/project/InstructionJourneyTest.java` | Modifier | Compléter la simulation de panne avant le changement d’acteur. |
| `src/test/java/org/jaalon/iacockpit/project/InstructionRepository.java` | Lire | Repérer le chemin temporaire, les deux SHA et le relevé des lectures. |
| `workspace/src/main/java/org/jaalon/iacockpit/project/InstructionService.java` | Lire | Suivre la reprise à partir de la révision journalisée. |

### Signatures / Structures

Réutiliser `Context resume(UUID projectId, UUID attemptId)`, `Journal journal(UUID projectId, UUID attemptId)`, `long count(UUID id)` et le contexte `initial`. Sauvegarder la valeur `Optional<Path>` de `repository.repository` avant la panne.

### Tests à implémenter

1. Conserver le refus de reprise lorsque A est révoqué. Réautoriser A et B comme dans le parcours actuel, garder le profil et HEAD en B, l’acteur autorisé et la tentative initiale. Relever le nombre de lignes juste avant la panne et vider le relevé des lectures.
2. Simuler l’indisponibilité avec `Optional.empty()`. Exiger sur `service.resume(project, attempt)` une `BadRequestException` explicite sans `private-marker` ni cause sensible. Vérifier l’absence de lecture en B, l’égalité du journal avec `initial.journal()` et le nombre inchangé de lignes. Restaurer la valeur sauvegardée dans un bloc `finally`.
3. Vider le relevé des lectures et reprendre dans une nouvelle transaction, sans nouvelle préparation. Exiger l’égalité intégrale avec `initial`, documents et ordre inclus. Comparer les lectures au journal initial préfixé par le SHA A. Vérifier que HEAD reste en B, que le journal et le nombre de lignes restent identiques. Maintenir les refus pour l’acteur non autorisé.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, uniquement dans l’environnement isolé iac036 fourni par le coordinateur, données fictives, dépôt Git temporaire, PostgreSQL 17 jetable, boucle locale et ports dynamiques exclusivement, Dev Services désactivé. Exécuter `.\gradlew.bat --offline --no-daemon --max-workers=2 :test --tests '*InstructionJourneyTest'`.
2. Exiger le code 0, le parcours exécuté dans le XML JUnit sans échec, erreur ni omission, zéro divergence ou fuite, aucun test supprimé ou désactivé. Vérifier l’arrêt de la base avec le coordinateur.
3. Joindre l’empreinte testée, le refus pendant la panne, les contrôles du contexte et du journal après restauration et l’avis indépendant de qa_robustesse. Seul le coordinateur renomme en `task-003-done.md` après validation.

### Documentation

Dans le reçu pour story-docs sur GO, expliquer que la reprise exige le retour du dépôt et une révision initiale toujours approuvée. Le test porte sur le service Java, sans nouvelle route HTTP. Conserver l’audit intact.

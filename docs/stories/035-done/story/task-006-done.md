# Tâche #006 - Story #035 : Vérifier les mutations après migration jusqu’à 1.5.0

## Objectif
Réactiver la vérification des mutations sur un schéma historique après les migrations 1.4.0 et 1.5.0 afin de débloquer 001 et la qualification 005.

## Contexte
- NFR: NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-005 NFR-Q-009
- [Story #035](../story.md) C1 et C3, [fiche B03](../validation/2026-12-27-2328-0178e43/B03.md), [conception](../conception.md) et [protocole](../non-fonctionnel.md)
- Constats : B03
- Dépend de : Aucune
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Priorité : P1

## Prompt
Sur mandat distinct, lire AGENTS.md et CONTRIBUTING.md. JDK 25, tests et commentaires en anglais. Aucun commit ni publication. Confirmer le scénario sur PostgreSQL de test isolé. Le rapport full035 sur 0178e43 signale une migration attendue contre deux depuis la base 1.3.0. Vérifier la liste réelle avant de modifier les attentes. Si elle diffère, arrêter et transmettre la divergence. Préserver la cible initiale, les données témoins et les contrôles hérités.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/test/java/org/jaalon/iacockpit/gateway/UpgradedMutationTest.java | Modifier | Aligner les deux assertions des lignes 81 et 82 |
| src/main/resources/db/migration/V1.4.0__mutation_events.sql et V1.5.0__project_profile.sql | Lire | Confirmer les deux versions sans modifier le produit |

### Signatures / Structures
Dans upgradeExistingDatabase(), contrôler exactement migrated.migrationsExecuted et migrated.targetSchemaVersion après migrate() sans cible. Conserver Upgrade et MutationAssertions.

### Tests à implémenter
- Exiger exactement deux migrations et la version finale 1.5.0. Refuser toute version différente, migration manquante ou excédentaire, sans dériver les attentes du résultat obtenu.
- Vérifier que les assertions existantes sur la réponse historique, l’action de révision 7 et le journal vide sont atteintes. Contrôler que les tests hérités de mutation, y compris les refus, passent réellement.

### Critère de fin - tests verts
Depuis la racine avec les dépendances hors ligne et la base jetable disponibles.

~~~powershell
.\gradlew.bat --offline -x installWeb --max-workers=2 checkstyleTest test --tests '*UpgradedMutationTest' --tests '*FreshMutationTest'
python -B tools/workflow.py --story 035
~~~

Codes zéro, aucun cas ignoré, aucun initializationError. Transmettre les deux rapports XML au relecteur puis au coordinateur pour la qualification complète de 005 sur candidat actualisé. Renommage en task-006-done.md réservé au coordinateur après validation.

### Documentation
Consigner commandes, résultats avant et après, compteurs, durée et limites dans le reçu suivant. Aucun changement de contrat HTTP ou de guide utilisateur pour cette correction de test.
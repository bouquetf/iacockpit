# Tâche #021 - Story #001 : Valider les entrées avant persistance

## Objectif
Valider les entrées avant persistance.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M13
- Fiche : [M13](../validation/2026-12-20-1316-494158b/M13.md) · P1 · à confirmer
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Tâche #017
- Alignement sur les travaux terminés — 002 et 003.

Les contrôles de clé rejettent le vide mais ne bornent pas la longueur à 255 avant INSERT. Le titre obligatoire et les noms ou titres de plus de 255 caractères peuvent aussi atteindre des contraintes SQL. Risque de 500 sur saisie invalide.

## Prompt
Commencer par caractériser le risque. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, appliquer la correction suivante.

Appliquer les limites du schéma avant toute écriture. Mutualiser la validation des clés sur POST, PATCH et DELETE de lien. Distinguer champ omis en PATCH et titre requis à la création. Préserver les données existantes.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/ pour les classes Java, action/ActionResource.java:39–100, project/ProjectResource.java:44–77, action/ActionCreateRequest.java:5 et src/main/resources/db/migration/V1.1.0__projects.sql:13, V1.2.0__actions.sql:3 | Examiner | Limiter la correction aux sources nécessaires |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java et project/ProjectResourceTest.java | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
ActionCreateRequest.title(), ProjectCreateRequest.name(), Idempotency-Key, ActionPatchRequest et ProjectPatchRequest.

### Tests à implémenter
Envoyer une création valide avec clé ASCII de 255 puis 256 caractères, varier séparément titre absent, titre ou nom trop long. Tester les mêmes bornes en modification et liaison.

Paramétrer 255 et 256 caractères indépendamment pour chaque champ. Vérifier la réutilisation d’une clé valide après rejet du corps, et le rejeu après succès.

- [ ] Accepter la borne valide et refuser les valeurs invalides en 4xx documenté, sans écriture métier, clé ni audit de succès. Conserver les rejouages et la sémantique PATCH.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_robustesse, renommer en `task-021-done.md` et l’exemple en `task-021-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter les bornes et erreurs de validation dans `docs/guides/gestion-projets-actions.md` si nécessaire. Aligner les annotations OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-021-examples.http`

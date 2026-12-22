# Tâche #036 - Story #001 : Aligner l’adresse du contrat OpenAPI dans l’architecture

## Objectif
Donner au lecteur du lot 1 la même adresse JSON que celle utilisée pour générer le client TypeScript.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M27
- Fiche : [M27](../validation/2026-12-20-1636-494158b/M27.md) · P3 · à corriger
- Responsable : `fix_contrat` · Relecture : `qa_regression`
- Dépend de : Aucune

## Prompt
Comparer les adresses avant modification. Dans la rubrique OpenAPI du document d’architecture, remplacer `http://localhost:8080/openapi` par `http://localhost:8080/q/openapi?format=json`. L’adresse correspond au lancement local par défaut. Ne rien déduire du comportement de l’ancienne adresse, qui n’a pas été interrogée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| docs/architecture/architecture-lot-1.md | Modifier | Corriger uniquement l’adresse dans la rubrique OpenAPI. |
| docs/guides/gestion-projets-actions.md et web/scripts/generate-api.mjs | Examiner | Comparer le guide et la valeur par défaut de `specUrl`. |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java | Examiner | Vérifier le contrat avec `actionResponseContracts()`. |

### Signatures / Structures
Conserver `GET /q/openapi?format=json`, la configuration, les schémas et le client généré. Aucune modification d’API ni régénération.

### Tests à implémenter
Réutiliser le test existant sans modifier la suite.

- [ ] Vérifier que les trois fichiers indiquent la même adresse JSON et que la rubrique corrigée ne mentionne plus `http://localhost:8080/openapi`.
- [ ] Vérifier que le test obtient un HTTP 200, lit le JSON et confirme que `ActionProjectLinkRequest` exige `projectId`.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, comparer les lignes avant et après correction avec la première commande. Exécuter ensuite le test sur PostgreSQL Dev Services isolé. Exiger un code 0 pour chaque commande et vérifier que le test a bien été exécuté.

```powershell
rg -n 'openapi' docs/architecture/architecture-lot-1.md docs/guides/gestion-projets-actions.md web/scripts/generate-api.mjs
.\gradlew.bat test --tests '*ActionResourceTest.actionResponseContracts'
```

Joindre les lignes comparées et le résultat du test. Ne supprimer ni désactiver aucun test. Après validation et relecture indépendante, renommer le prompt en `task-036-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Limiter la correction à la rubrique OpenAPI de `docs/architecture/architecture-lot-1.md`. Aucun exemple HTTP à créer.

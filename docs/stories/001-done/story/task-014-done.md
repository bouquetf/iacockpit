# Tâche #014 - Story #001 : Mesurer le coût de chargement des liens secondaires

## Objectif

Si confirmé, borner les lectures sans changer droits, filtrage, ordre attendu ou identité des actions.

## Contexte

- [Story #001](../story.md) · [Fiche M06](../validation/2026-12-20-1110-494158b/M06.md) · P2
- Constats : M06
- Dépend de : Tâche #003
- Responsable : `fix_backend` · Relecture : `qa_performance`
- Alignement sur la tâche #003, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Comparer les requêtes SQL pour 1, 10 et 100 liens sur des données de test. La boucle findById et la déduplication imbriquée suggèrent une croissance coûteuse, non mesurée.

## Prompt

Compter les requêtes SQL sur des jeux contrôlés avant de modifier le code. Si le coût augmente par lien, regrouper les lectures et dédupliquer par UUID sans altérer droits, ordre ni rattachement. Si le risque est infirmé, restituer uniquement les mesures et la preuve.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/action/ActionService.java` | Examiner et adapter | ActionService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionRepository.java` | Examiner et adapter | ActionRepository.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionProjectLinkRepository.java` | Examiner et adapter | ActionProjectLinkRepository.java et son contrat avec les appelants |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Compléter | Vérifier le contrat réel sur PostgreSQL |

### Signatures / Structures

Comparer listActionsForProject(projectId, includeLinked) avec 1, 10 puis 100 liens à cache comparable. Isoler les lectures nécessaires au contrôle des droits.

### Tests à implémenter

Mesurer avant/après, vérifier absence de requête par lien si confirmé, unicité, cas vide, includeLinked=false et projet inaccessible. Éviter les seuils temporels dépendants du poste.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-014.md` en `task-014-done.md` et `task-014-examples.http` en `task-014-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser les mesures SQL et la stratégie retenue.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-014-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

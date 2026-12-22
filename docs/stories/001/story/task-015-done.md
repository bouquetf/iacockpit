# Tâche #015 - Story #001 : Typer les réponses du contrat des actions

## Objectif

Déterminer si la perte de type vient du schéma ou du générateur. Corriger la source confirmée, sans édition manuelle du client généré.

## Contexte

- [Story #001](../story.md) · [Fiche M07](../validation/2026-12-20-1110-494158b/M07.md) · P2
- Constats : M07
- Dépend de : Tâche #004
- Responsable : `fix_contrat` · Relecture : `qa_regression`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Comparer les réponses GET et PATCH au schéma OpenAPI courant et au client qui expose Promise<any>. Régénérer uniquement dans une copie isolée. Le PATCH 200 expose un schéma JSON vide.

## Prompt

Déclarer les réponses JSON et les statuts sans corps dans le contrat Quarkus. Comparer le schéma servi à celui du client dans une copie isolée, puis régénérer les sources par le script du dépôt. Ne pas modifier à la main le code généré.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/action/ActionResource.java` | Examiner et adapter | ActionResource.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/action/ActionDTO.java` | Examiner et adapter | ActionDTO.java et son contrat avec les appelants |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Compléter | Vérifier le contrat réel sur PostgreSQL |
| `web/scripts/generate-api.mjs`, `web/src/generated/` | Vérifier et régénérer | Client conforme au contrat servi |
| `web/tests/e2e/ui.test.ts` | Compléter | Parcours sur application empaquetée |

### Signatures / Structures

GET et PATCH 200 décrivent ActionDTO. POST de création renvoie 201 avec Location et ETag. Les liens 204 restent sans corps. Préserver les préconditions et réponses d’erreur.

### Tests à implémenter

Tester les schémas de /q/openapi?format=json, la présence du type en sortie du client, les consommateurs TypeScript et deux générations consécutives sans dérive.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Après le build, exécuter la génération dans une copie isolée avec OPENAPI_URL pointant sur le schéma de cette version. Répéter puis comparer avant de reporter les fichiers générés.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
npm.cmd --prefix web run generate:api
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-015.md` en `task-015-done.md` et `task-015-examples.http` en `task-015-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser les réponses et la régénération du client.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-015-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

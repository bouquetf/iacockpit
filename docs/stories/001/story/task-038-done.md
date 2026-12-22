# Tâche #038 - Story #001 : Exiger If-Match dans le contrat des modifications

## Objectif
Empêcher à la compilation l’envoi d’une modification sans révision, conformément au contrôle HTTP existant.

## Contexte
- Story #001 : [Projets et actions](../story.md), critères 4 et 5, spécification lignes 105 et 113.
- Constats : M28
- Fiche : [M28](../validation/2026-12-20-1719-494158b/M28.md) — P2
- Responsable : fix_contrat
- Relecteur : qa_regression
- Dépend de : Aucune
- Alignement sur 002, 003 et les réponses typées de 037.

## Prompt
Caractériser les quatre paramètres dans le JSON du build, les types et les refus HTTP avant correction. Pour chaque écart confirmé, rendre obligatoire le paramètre OpenAPI sans changer le traitement des requêtes ni le générateur. Si infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit, project/ProjectResource.java:99 et action/ActionResource.java:79,108,137 | Annoter | Suivre le modèle @Parameter(required = true) sur les en-têtes. |
| Sous src/test/java/org/jaalon/iacockpit, project/ProjectResourceTest.java, action/ActionResourceTest.java et InputValidationAssertions.java | Compléter | Vérifier publication, refus et atomicité. |
| web/src/generated/ | Régénérer | Reporter le résultat complet sans retouche manuelle. |
| web/tests/project-contract.test.ts et action-contract.test.ts | Compléter | Vérifier les quatre interfaces et les consommateurs. |

### Signatures / Structures
Sous /api/v1, vérifier PATCH /projects/{id}, PATCH /actions/{id}, POST /actions/{id}/project-links et DELETE /actions/{id}/project-links/{projectId}. Exiger name If-Match, in header, required true et schema.type string. Exiger `ifMatch: string` dans ApiV1ProjectsIdPatchRequest, ApiV1ActionsIdPatchRequest, ApiV1ActionsIdProjectLinksPostRequest et ApiV1ActionsIdProjectLinksProjectIdDeleteRequest.

### Tests à implémenter
- [ ] Pour chaque interface, accepter une commande complète puis rejeter la même sans ifMatch avec @ts-expect-error documenté dans une fonction non appelée. Laisser les créations projet et action valides sans cette propriété.
- [ ] Avec un acteur autorisé, préparer deux projets et une action du premier. Pour chaque opération, omettre uniquement If-Match. Exiger 428, objet, liens, révision et journal inchangés. Réutiliser la clé avec l’ETag courant, attendre 200 et DTO pour PATCH, 204 sans corps pour les liens. Vérifier nouvel ETag, rejeu identique sans double audit et 412 avec clé neuve et révision périmée sur une commande valide.
- [ ] Comparer les quatre paramètres publiés en test et en production. Conserver les assertions de 037, les droits et les erreurs typées.

### Critère de fin - tests verts (obligatoire)
Depuis la racine d’une copie isolée du travail complet avec JDK 21, Docker, dépendances web du verrou et PostgreSQL Dev Services sans surcharge de datasource, exécuter après annotation :

```powershell
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
.\gradlew.bat quarkusBuild
```

Selon le guide de 037, préparer deux copies isolées A et B avec le même build/openapi/openapi.json frais, dépendances installées et destinations web/src/generated initialement vides. Dans chacune, depuis la racine, sans service de l’hôte :

```powershell
node --input-type=module -e "import {readFileSync} from 'node:fs'; process.env.OPENAPI_URL='data:application/json;base64,'+readFileSync('build/openapi/openapi.json').toString('base64'); await import('./web/scripts/generate-api.mjs')"
```

Depuis la copie de travail, définir $copieA et $copieB avec les chemins absolus, comparer A et B, reporter A à l’identique puis vérifier le client livré et la suite complète.

```powershell
git diff --no-index -- (Join-Path $copieA web/src/generated) (Join-Path $copieB web/src/generated)
git diff --no-index -- web/src/generated (Join-Path $copieA web/src/generated)
.\gradlew.bat build
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
```

Exiger codes 0, comparaisons vides, aucun test supprimé ou désactivé. Joindre extraits des quatre paramètres, contrôles négatifs et rapports. Après validation et relecture indépendante uniquement, renommer en task-038-done.md et task-038-examples-done.http.

### Documentation
Préciser dans docs/guides/gestion-projets-actions.md les quatre commandes exigeant l’ETag et la migration des appels TypeScript.

### Exemples d'API
`docs/stories/001/story/task-038-examples.http`, uniquement sur instance de test isolée.

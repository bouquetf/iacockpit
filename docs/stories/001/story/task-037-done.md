# Tâche #037 - Story #001 : Aligner le contrat projet, les erreurs de validation et le client TypeScript

## Objectif
Garantir que les consommateurs reçoivent les statuts, en-têtes et objets décrits par OpenAPI lors des créations, lectures et modifications de projets. Rendre les erreurs de validation et de transition prévisibles pour les projets et les actions.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md), lot 1, [spécification](../../../specification/specification.md) ligne 113
- Constats : B07
- Fiche : [B07](../validation/2026-12-20-1657-494158b/B07.md) · P1 · bloquante
- Responsable : `fix_contrat` · Relecture indépendante : `qa_regression`
- Dépend de : Aucune
- Références : tâches 002, 003 et 004. Préserver les succès action de 015 et l’adresse OpenAPI de 036.

## Prompt
Commencer par caractériser les réponses HTTP et le JSON de `GET /q/openapi?format=json` dans Quarkus Test. Le contrat annonce 200 à la création projet et le client perd le type des réponses. Le corps réel du 400 reste à mesurer. Conserver les preuves avant et après. Corriger les annotations et uniquement les comportements dont les tests démontrent l’écart. Conserver les règles de droits, de transition, de transaction, d’audit et de rejeu.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/project/ProjectResource.java`, `ProjectService.java` | Examiner et corriger | Décrire les réponses et traiter les transitions interdites. |
| Sous la même racine, `core/exception/`, `action/ActionResource.java`, `action/ActionService.java` | Adapter si nécessaire | Mutualiser les problèmes de validation et de transition sans intercepter les autres erreurs. |
| `src/test/java/org/jaalon/iacockpit/{project/ProjectResourceTest,action/ActionResourceTest,InputValidationAssertions}.java` | Compléter | Comparer HTTP, OpenAPI et effets persistés. |
| `web/src/generated/`, `web/src/components/`, `web/tests/` | Régénérer puis adapter les consommateurs et tests | Vérifier les signatures et les doublures avec le vrai type projet. |
| `docs/guides/gestion-projets-actions.md` | Compléter | Publier les réponses et la procédure de vérification isolée. |

### Signatures / Structures
- `POST /api/v1/projects` renvoie 201 avec Location et ETag. `GET` et `PATCH /api/v1/projects/{id}` renvoient 200 avec ETag. Décrire les en-têtes comme chaînes et les trois corps JSON par référence à `ProjectDTO`.
- `ProjectResourceApi.apiV1ProjectsPost`, `apiV1ProjectsIdGet` et `apiV1ProjectsIdPatch` doivent retourner `Promise<ProjectDTO>`. Conserver les variantes `Raw` pour accéder aux en-têtes.
- Décrire les 400 concernés en `application/problem+json` avec un schéma commun inspiré de `UnauthorizedExceptionMapper.ProblemDetail`. Stabiliser le type, le titre, le statut et le détail public. Exclure valeurs rejetées, identités, clés et traces internes. Conserver les 403/404 et documenter les 409, 412, 428 applicables.

### Tests à implémenter
- [ ] Comparer les trois réponses projet au contrat publié, y compris UUID, Location, ETag et révision. Faire échouer le test si POST annonce 200, si un schéma est vide ou si un en-tête attendu manque.
- [ ] Tester un nom blanc, un titre blanc et les transitions interdites depuis CLOSED et COMPLETED. Inclure un renommage dans le PATCH interdit pour détecter une écriture partielle. Vérifier 400, type MIME, corps conforme au schéma publié et absence de fuite. Contrôler données, révision et journal inchangés. Corriger la commande avec la même clé puis la rejouer et compter une seule écriture validée.
- [ ] Vérifier 409 pour une clé déjà consommée avec une autre commande, 412 avec une ancienne révision et 428 sans If-Match. Préserver les tests de droits, les succès action et les liens 204 sans corps.
- [ ] Ajouter un contrôle TypeScript qui échoue si les trois retours redeviennent `any` ou divergent de `ProjectDTO`. Vérifier le décodage avec les méthodes générées et des réponses réalistes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine d’une copie isolée contenant le travail local complet, utiliser JDK 21, Docker et les dépendances web du verrou. Exécuter uniquement sur PostgreSQL Dev Services isolé, sans surcharge de datasource, sans base persistante ni service de l’hôte. Vérifier le démarrage de Dev Services dans les logs. Caractériser avant correction puis répéter après correction.

```powershell
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
.\gradlew.bat quarkusBuild
```

Contrôler la fraîcheur de `build/openapi/openapi.json` et sa concordance avec les opérations vérifiées dans les tests. Dans deux copies indépendantes A et B du travail corrigé avec ce même JSON, dépendances installées et destination de génération initialement vide, lancer depuis chaque racine la commande suivante. Elle fournit le JSON directement au générateur dans le processus Node, sans requête vers le localhost de l’hôte. Ne jamais lancer la génération avec l’adresse par défaut.

```powershell
node --input-type=module -e "import {readFileSync} from 'node:fs'; process.env.OPENAPI_URL='data:application/json;base64,'+readFileSync('build/openapi/openapi.json').toString('base64'); await import('./web/scripts/generate-api.mjs')"
```

Depuis A, définir `$copieB` avec le chemin absolu de B. Exiger un diff vide, fichiers non suivis inclus. Reporter le résultat identique complet sans retouche manuelle et adapter les consommateurs dans la copie de travail. Depuis sa racine, lancer les cinq dernières commandes.

```powershell
git diff --no-index -- web/src/generated (Join-Path $copieB 'web/src/generated')
.\gradlew.bat build
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
```

Exiger un code 0 après correction, sans régression, test supprimé ni désactivé. Joindre les extraits HTTP et OpenAPI avant/après, le résultat de comparaison et les rapports de tests. Après validation et relecture indépendante, renommer en `task-037-done.md` et `task-037-examples-done.http`. Laisser les deux fichiers ouverts en cas d’échec.

### Documentation
Dans le guide, préciser les codes, les types, les en-têtes, un exemple de problème anonymisé et la génération reproductible depuis le contrat du build. Garder les historiques d’audit intacts.

### Exemples d'API
`docs/stories/001/story/task-037-examples.http` illustre le scénario automatisé. Fournir uniquement l’URL d’une instance de test isolée adossée à PostgreSQL Dev Services. Sans cette instance, s’en tenir aux tests Quarkus.

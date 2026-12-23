# Tâche #052 - Story #001 : Confirmer la source de génération du client

## Objectif
Obtenir un client reproductible à partir du contrat applicatif.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M30
- Fiche : [M30](../validation/20261220-214216-0aba098/M30.md) — P1
- Responsable : fix_contrat
- Relecteur : qa_regression
- Dépend de : Aucune
- Hypothèse de départ — révision 0aba098 avec travail local. Vérifier les écarts avant intervention.

## Prompt
Mesurer d’abord sur deux copies isolées la différence entre le schéma du serveur de test et celui du JAR, notamment servers, runtime.ts et les deux guides. Écarter les ressources de tests. Identifier la source canonique avant intervention. Préserver le choix de l’origine courante et ne jamais éditer le client généré à la main. Distinguer les diagnostics IDE de la tâche #043.
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, tests, exemples et commits. Conserver les preuves avant et après. Si le risque est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `web/scripts/generate-api.mjs` | Modifier si nécessaire | Obtenir un client reproductible à partir du contrat applicatif. |
| `web/scripts/normalize-client.mjs` | Modifier si nécessaire | Obtenir un client reproductible à partir du contrat applicatif. |
| `web/src/api.ts` | Vérifier | Obtenir un client reproductible à partir du contrat applicatif. |

### Signatures / Structures
OPENAPI_URL, normalizeClient, Configuration.basePath.

### Tests à implémenter
Comparer les 34 fichiers de référence et deux générations à entrée constante. Vérifier sur copie qu’une dérive volontaire dans un modèle du schéma est détectée. Expliquer tout changement de nombre de fichiers.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine sous Windows avec Java 21, Node et dépendances web installées, exécuter les contrôles suivants. Sur chaque copie depuis sa racine avec `OPENAPI_URL` défini, `npm.cmd --prefix web run generate:api`, puis `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test`, `npm.cmd --prefix web run build`.
2. Zéro erreur ou avertissement, y compris au profil IntelliJ du dépôt. Aucun test désactivé ou supprimé. Livrer ensemble changement et tests.
3. Après validation et relecture indépendante uniquement, renommer en `task-052-done.md` et `task-052-examples-done.http`.

### Documentation
Consigner le résultat et les limites en français pour story-docs à la livraison. Vérifier la cohérence de `docs/guides/gestion-projets-actions.md` avec le comportement observé.

### Exemples d'API (si applicable)
`docs/stories/001/story/task-052-examples.http` sur environnement isolé uniquement.

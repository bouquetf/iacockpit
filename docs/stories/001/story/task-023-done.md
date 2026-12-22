# Tâche #023 - Story #001 : Qualifier les dépendances signalées par npm

## Objectif
Qualifier les dépendances signalées par npm.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M15
- Fiche : [M15](../validation/2026-12-20-1316-494158b/M15.md) · P2 · à confirmer
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Aucune
- Alignement sur les travaux terminés — 013.

Le rapport de la tâche 013 compte sept paquets signalés dont trois critiques en outillage. React Router est déclaré sans import dans web/src. Le déploiement Quarkus livre dist, pas le serveur Vite ou l’UI Vitest. L’exposition en développement reste à établir.

## Prompt
Commencer par caractériser le risque. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, appliquer la correction suivante.

En copie isolée, installer par npm.cmd --prefix web ci puis comparer npm.cmd --prefix web audit --json et npm.cmd --prefix web audit --omit=dev --json. Distinguer alerte et échec du registre. Tracer les chemins avec npm.cmd --prefix web ls --all, vérifier le contenu de dist et les usages de test. Éviter les mises à niveau forcées.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/package.json:6–39, web/vite.config.ts:6–21 et build/validation/audit013.json | Examiner | Limiter la correction aux sources nécessaires |
| web/package-lock.json et web/tests/e2e/workflow.test.ts | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
dependencies, devDependencies, package-lock.json, scripts build et test, configuration Vite.

### Tests à implémenter
Comparer npm audit --json et npm audit --omit=dev --json en copie isolée avec le verrou. Examiner les imports réellement compilés et les conditions des avis, sans sondage externe de l’application.

Comparer les rapports avant et après, distinguer dépendances livrées et outils, vérifier que les imports utilisés restent résolus et que les paquets retirés ne sont plus directs. Refaire une installation propre.

- [ ] Documenter le traitement de chaque avis selon l’usage. Retirer les dépendances inutilisées ou corriger les expositions établies sans mise à niveau forcée. Vérifier installation propre, lint, compilation, tests et E2E.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
npm.cmd --prefix web ci
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_statique, renommer en `task-023-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter les avis, versions, conditions d’exposition et risques résiduels dans `docs/guides/gestion-projets-actions.md` si nécessaire.

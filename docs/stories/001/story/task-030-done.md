# Tâche #030 - Story #001 : Signaler les erreurs de lecture des projets et permettre la reprise

## Objectif
Distinguer une panne de la liste vide et d’une fiche absente (critère 1).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M22
- Fiche : [M22](../validation/2026-12-20-1514-494158b/M22.md) · P2 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
Caractériser d’abord le cas dans ProjectList et ProjectDetail. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, limiter la correction à l’interface et conserver le contrat, le client généré et les protections du serveur.

Reprendre le modèle de reprise des actions de la tâche 025 pour les deux lectures de projets. Afficher une alerte accessible et une reprise clavier en cas de panne. Distinguer une absence réelle, masquer les données refusées même en cache et préserver les brouillons autorisés.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectList.tsx et web/src/components/ProjectDetail.tsx | Adapter | Distinguer une panne de la liste vide et d’une fiche absente (critère 1). |
| web/tests/components.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Exploiter isError, error et refetch de useQuery pour ['projects'] avec projectApi.apiV1ProjectsGet() et ['project', projectId] avec projectApi.apiV1ProjectsIdGet({ id: projectId }). Distinguer error.response.status après garde de type.

### Tests à implémenter
- [ ] Sans cache, simuler séparément un 503 persistant sur liste et détail. Exclure les messages de liste vide et de fiche absente. Contrôler aussi 403 avec cache, 404 du détail et 200 avec liste vide.
- [ ] Sous Chromium, rétablir le service puis réessayer avec Tab et Entrée. Vérifier les données du bon projet, la disparition de l’alerte et zéro écriture. Répéter avec un brouillon et une actualisation en échec, vérifier la saisie après reprise.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Ne supprimer ni désactiver aucun test et conserver les références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre les assertions avant et après, le rapport Chromium, les fichiers concernés et les limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-030-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter les messages de lecture et la reprise clavier dans `docs/guides/gestion-projets-actions.md`.

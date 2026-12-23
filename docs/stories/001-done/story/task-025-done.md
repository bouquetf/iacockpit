# Tâche #025 - Story #001 : Distinguer une lecture refusée d’une liste vide

## Objectif
Réserver le message de liste vide à une lecture réussie sans action (critère 1).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M17
- Fiche : [M17](../validation/2026-12-20-1405-494158b/M17.md) · P2 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
La tâche 017 autorise un refus des actions malgré un projet lisible. Traiter séparément chargement, erreur et succès de la requête des actions. Annoncer l’échec sans exposer de détails internes et proposer une reprise accessible au clavier. Garder le formulaire monté lors d’une nouvelle lecture pour préserver la saisie.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectDetail.tsx | Adapter | Distinguer les états de lecture et permettre de relancer uniquement le GET des actions. |
| web/tests/components.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios ci-dessous sur données isolées. |

### Signatures / Structures
useQuery avec la clé ['projectActions', projectId] et projectApi.apiV1ProjectsProjectIdActionsGet({ projectId, includeLinked: true }). Conserver le contrat du composant.

### Tests à implémenter
- [ ] Simuler projet 200 puis actions 403 sans cache après épuisement des tentatives. Vérifier une alerte accessible sans contenu confidentiel ni message de liste vide. Comparer à 200 avec [] qui seul annonce une liste vide.
- [ ] Saisir un brouillon, simuler une panne temporaire puis relancer au clavier. Vérifier que l’action confirmée apparaît une fois, que l’alerte disparaît et que le brouillon reste intact sans POST, PATCH ou DELETE.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Maintenir toutes les assertions existantes.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre preuves avant et après, fichiers concernés et limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-025-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter la reprise après échec de lecture dans `docs/guides/gestion-projets-actions.md`.

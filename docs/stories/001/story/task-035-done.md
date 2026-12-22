# Tâche #035 - Story #001 : Protéger la cible de liaison pendant une panne de liste

## Objectif
Préserver le choix seul lors d’un changement d’action pendant une panne. Critère 3.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M26
- Fiche : [M26](../validation/2026-12-20-1605-494158b/M26.md) · P3 · à corriger
- Responsable : `fix_interface` · Relecture : `qa_navigation`
- Dépend de : Aucune

## Prompt
Reproduire le cas distinct des tâches #019 et #030. Distinguer le choix mémorisé de la cible encore autorisée. Garder la protection du brouillon pendant l’indisponibilité, masquer les choix inaccessibles et revalider la cible avant tout envoi.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx et web/src/components/ProjectDetail.tsx | Examiner | Limiter la correction à la cause confirmée. |
| web/tests/components.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Conserver selectedProjectId comme intention locale, linkTargetId comme cible validée et onDraftChange(dirty) pour informer le parent.

### Tests à implémenter
- [ ] Dans Alpha, éditer la première de deux actions et choisir Beta sans toucher au titre ni à l’état. Faire échouer uniquement GET /api/v1/projects avec 503. Éditer la seconde, refuser l’abandon puis rétablir la liste. Retrouver Beta si autorisé.
- [ ] Accepter l’abandon et vérifier la seconde action sans cible. Couvrir aussi 403 et retrait de Beta. Aucune cible interdite affichée ou envoyée, aucun POST ou PATCH implicite.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande sur la pile isolée du dépôt. Conserver tous les tests, assertions et références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre preuves avant et après, rapports et limites. Après validation et relecture indépendante, renommer le prompt en task-035-done.md. Sinon laisser la tâche ouverte.

### Documentation
Vérifier et préciser si nécessaire la reprise du choix de liaison dans `docs/guides/gestion-projets-actions.md`.

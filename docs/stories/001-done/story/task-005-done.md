# Tâche #005 - Story #001 : Isoler les brouillons par projet

## Objectif

Aucune mutation sur Alpha depuis Beta. Traiter explicitement le brouillon au changement de contexte, y compris au retour vers un projet en cache.

## Contexte

- [Story #001](../story.md) · [Fiche B01](../validation/2026-12-20-1110-494158b/B01.md) · P0
- Constats : B01
- Dépend de : Tâche #004
- Responsable : `fix_interface` · Relecture : `qa_navigation`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Ouvrir Initial dans Alpha, saisir Draft, passer à Beta sans enregistrer, puis valider From Beta à 390 px. Beta affiche une liste vide mais le formulaire conserve Initial. Le PATCH 200 a changé l’action d’Alpha et le brouillon a disparu.

## Prompt

Changer de projet pendant une édition ne doit jamais transférer la cible d’écriture. Séparer l’état par projectId, y compris si React Query sert la nouvelle vue depuis le cache. Prévoir une confirmation avant abandon d’un brouillon ou sa restauration explicite. Une réponse tardive de A ne doit pas effacer la saisie de B.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/src/App.tsx` | Examiner et adapter | Sélection active et identité de la vue de détail |
| `web/src/components/ProjectDetail.tsx` | Examiner et adapter | ProjectDetail.tsx et son contrat avec les appelants |
| `web/src/components/ActionForm.tsx` | Examiner et adapter | ActionForm.tsx et son contrat avec les appelants |
| `web/tests/e2e/workflow.test.ts` | Compléter | Parcours sur application empaquetée |
| `web/tests/components.test.tsx` | Compléter | États intermédiaires et erreurs simulées |

### Signatures / Structures

Vérifier le couple projectId/action.id au moment de la soumission. Une création utilise le primaryProjectId actif, une édition conserve la cible explicitement ouverte.

### Tests à implémenter

Éditer Alpha puis sélectionner Beta. Contrôler le contenu du formulaire et les requêtes réseau, revenir à Alpha, tester annulation et réponse retardée. Après sauvegarde dans Beta, recharger et vérifier qu’Alpha est inchangé.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-005.md` en `task-005-done.md`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser le devenir des brouillons au changement de projet.

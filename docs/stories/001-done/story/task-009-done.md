# Tâche #009 - Story #001 : Modifier un projet depuis sa fiche

## Objectif

Proposer une édition accessible avec annulation. Fournir révision et clé de commande, attendre la confirmation et préserver la saisie en cas de refus.

## Contexte

- [Story #001](../story.md) · [Fiche B03](../validation/2026-12-20-1110-494158b/B03.md) · P0
- Constats : B03
- Dépend de : Tâche #005
- Responsable : `fix_interface` · Relecture : `qa_metier`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Créer puis sélectionner un projet. Aucune commande ne permet d’éditer ses données malgré le PATCH serveur. La story exige cette opération.

## Prompt

Ajouter un formulaire accessible pour modifier le nom, la description et les transitions de statut autorisées. Valider les champs, distinguer attente, refus et succès, conserver les valeurs saisies en cas d’erreur. Invalider les projections liste et détail uniquement après confirmation.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/src/components/ProjectDetail.tsx` | Examiner et adapter | ProjectDetail.tsx et son contrat avec les appelants |
| `web/src/components/ProjectList.tsx` | Examiner et adapter | ProjectList.tsx et son contrat avec les appelants |
| `web/tests/e2e/workflow.test.ts` | Compléter | Parcours sur application empaquetée |
| `web/tests/components.test.tsx` | Compléter | États intermédiaires et erreurs simulées |

### Signatures / Structures

Utiliser apiV1ProjectsIdPatch avec id, ifMatch contenant la révision entre guillemets, idempotencyKey et projectPatchRequest. Une commande différente reçoit une nouvelle clé.

### Tests à implémenter

Renommer au clavier, vérifier la liste et l’UUID après rechargement. Couvrir annulation, changement de projet, attente, saisie invalide, conflit et refus de transition depuis CLOSED.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-009.md` en `task-009-done.md` et `task-009-examples.http` en `task-009-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser l’édition et l’annulation d’un projet.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-009-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

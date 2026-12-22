# Tâche #032 - Story #001 : Stabiliser le focus à la réouverture d’une action

## Objectif
Garantir la saisie immédiate au clavier sans rouvrir l’état terminal. Critère 1.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : B06
- Fiche : [B06](../validation/2026-12-20-1605-494158b/B06.md) · P0 · à corriger
- Responsable : `fix_interface` · Relecture : `qa_navigation`
- Dépend de : Aucune

## Prompt
Reprendre la trace de la tâche #031 et caractériser le rappel différé de ProjectDetail. Vérifier si le setTimeout reprend le focus après la frappe. Assurer un transfert initial unique au montage ou à la sélection, sans déplacer le focus après une interaction. Préserver les brouillons, la resélection et le verrou des états terminaux.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectDetail.tsx | Examiner | Limiter la correction à la cause confirmée. |
| web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Conserver formHeadingRef, editingAction et la clé de ActionForm par UUID. Vérifier le transfert du titre de section vers Action Title.

### Tests à implémenter
- [ ] Pour CANCELLED et COMPLETED, sauvegarder Initial puis rouvrir dès que la ligne affiche le statut. Viser immédiatement le champ, Ctrl+A, saisir Renamed, vérifier valeur et focus avant Entrée. Refaire via Tab depuis Edit Action.
- [ ] Compter exactement un PATCH de renommage distinct de la transition, vérifier son 200 puis UUID, nom et état après rechargement. Interdire toute réouverture, temporisation fixe ou relance masquant un échec.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande sur la pile isolée du dépôt. Conserver tous les tests, assertions et références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre preuves avant et après, rapports et limites. Après validation et relecture indépendante, renommer le prompt en task-032-done.md. Sinon laisser la tâche ouverte.

### Documentation
Vérifier et préciser si nécessaire le chemin clavier dans `docs/guides/gestion-projets-actions.md`.

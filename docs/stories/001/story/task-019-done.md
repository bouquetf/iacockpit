# Tâche #019 - Story #001 : Prévenir la perte de saisie dans la fiche d’action

## Objectif
Prévenir la perte de saisie dans la fiche d’action.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M11
- Fiche : [M11](../validation/2026-12-20-1316-494158b/M11.md) · P1 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Tâche #018
- Alignement sur les travaux terminés — 005 et 011.

Une liaison réussie appelle onSuccess et ferme l’éditeur alors que seul projectId est envoyé. Sélectionner une autre action remonte aussi le formulaire sans vérifier actionDirty. La saisie est abandonnée sans décision.

## Prompt
Reproduire le défaut sur données isolées avant correction.

Avant une liaison ou un changement d’action, permettre d’annuler le geste ou d’abandonner explicitement la saisie. Préserver la protection au changement de projet et la révision du brouillon. Protéger également la saisie pendant la requête.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx:119–132 et ProjectDetail.tsx:72,95–103 | Examiner | Limiter la correction aux sources nécessaires |
| web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
actionDirty: boolean, onDraftChange, onSuccess: () => void, setEditingAction.

### Tests à implémenter
Dans un même projet, modifier le titre sans enregistrer puis confirmer un lien vers un autre projet. Refaire en ouvrant une autre action depuis Edit.

Tester annulation et abandon, échec réseau, navigation clavier et focus restauré. Compter les requêtes de liaison et vérifier le contenu du formulaire après annulation.

- [ ] Permettre de garder le brouillon ou de confirmer explicitement son abandon. Aucun PATCH implicite. Vérifier au clavier la liaison sans brouillon et le retour du focus.
- [ ] Automatiser les cas positifs et négatifs avec données isolées, conserver les assertions existantes.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur données de test isolées uniquement, exiger un code 0 pour chaque commande.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_navigation, renommer en `task-019-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter les choix proposés en présence de saisie dans `docs/guides/gestion-projets-actions.md` si nécessaire.

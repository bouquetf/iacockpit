# Tâche #011 - Story #001 : Restaurer le focus après une liaison

## Objectif

Rendre le focus visible sur une cible logique persistante, après succès et annulation. Vérifier le nom accessible du conteneur signalé par axe (aria-prohibited-attr, incomplet).

## Contexte

- [Story #001](../story.md) · [Fiche M04](../validation/2026-12-20-1110-494158b/M04.md) · P1
- Constats : M04
- Dépend de : Tâche #004
- Responsable : `fix_accessibilite` · Relecture : `qa_accessibilite`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — À 320 px, sélectionner Alpha au clavier, éditer une action, lier à Beta et confirmer. Le focus revient sur BODY à la disparition du bouton.

## Prompt

À la fermeture de la sélection, replacer le focus sur le déclencheur s’il subsiste ou sur un repère visible et pertinent. Contrôler les annonces d’erreur et le nom des conteneurs signalés par axe. Préférer une structure HTML native adaptée.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/src/components/ActionForm.tsx` | Examiner et adapter | ActionForm.tsx et son contrat avec les appelants |
| `web/src/components/ProjectDetail.tsx` | Examiner et adapter | ProjectDetail.tsx et son contrat avec les appelants |
| `web/tests/e2e/ui.test.ts` | Compléter | Parcours sur application empaquetée |

### Signatures / Structures

Utiliser les refs React existantes après rendu. Vérifier le nom accessible de #action-form-section et du sélecteur de projet sans ajouter de rôle superflu.

### Tests à implémenter

Parcourir par Tab, Maj+Tab, Entrée et flèches sans focus forcé dans le test. Tester succès, annulation et refus. Vérifier focus visible, ordre et alertes, puis relancer axe.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-011.md` en `task-011-done.md`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser le parcours clavier et les annonces à vérifier manuellement.

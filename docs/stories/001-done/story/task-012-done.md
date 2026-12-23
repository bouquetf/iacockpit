# Tâche #012 - Story #001 : Maintenir la lecture à largeur réduite

## Objectif

Garder les contrôles utilisables, les identifiants lisibles et les contenus accessibles sans troncature ni débordement global.

## Contexte

- [Story #001](../story.md) · [Fiche M05](../validation/2026-12-20-1110-494158b/M05.md) · P1
- Constats : M05
- Dépend de : Tâche #004
- Responsable : `fix_accessibilite` · Relecture : `qa_accessibilite`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — À 320 px avec deux projets et une action liée, doubler la taille de police racine. Largeur mesurée 503 px contre 320 px initialement. Cette simulation CSS ne mesure pas le zoom navigateur.

## Prompt

Identifier le premier élément qui impose une largeur minimale excessive. Adapter les colonnes flexibles et le retour à la ligne des noms et identifiants. Préserver les textes et contrôles sans masquer le débordement global.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/src/index.css` | Examiner et adapter | index.css et son contrat avec les appelants |
| `web/src/components/ProjectDetail.tsx` | Examiner et adapter | ProjectDetail.tsx et son contrat avec les appelants |
| `web/tests/e2e/ui.test.ts` | Compléter | Parcours sur application empaquetée |

### Signatures / Structures

Mesurer document.documentElement.scrollWidth et clientWidth après stabilisation avec un projet et une action liée. Distinguer doublement CSS du texte et zoom navigateur.

### Tests à implémenter

À 320 et 390 px, tester texte normal puis racine à 200 %, UUID et titres longs. Vérifier largeur sans défilement horizontal global et accès au bouton Edit. Revoir le rendu à 768 et 1440 px.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-012.md` en `task-012-done.md`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser les largeurs et agrandissements contrôlés.

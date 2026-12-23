# Tâche #018 - Story #001 : Conserver la révision du brouillon lors d’une resélection

## Objectif
Conserver la révision du brouillon lors d’une resélection.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : B05
- Fiche : [B05](../validation/2026-12-20-1316-494158b/B05.md) · P0 · à confirmer
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Alignement sur les travaux terminés — 010.

Edit remplace le DTO même si son UUID est inchangé. React conserve le titre et l’état saisis sous la même clé, mais If-Match est dérivé de la nouvelle prop. Une modification distante peut être écrasée sans le 412 prévu par le critère 5.

## Prompt
Commencer par caractériser le risque. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, appliquer la correction suivante.

Associer la copie initiale et sa révision au brouillon. Une resélection du même UUID ne doit pas remplacer sa base. Conserver la reprise explicite après conflit de la tâche 010.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectDetail.tsx:72,95 et ActionForm.tsx:26–32,97–100 | Examiner | Limiter la correction aux sources nécessaires |
| web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts | Adapter si nécessaire | Couvrir les cas ci-dessous |

### Signatures / Structures
editingAction: ActionDTO | null, setEditingAction(action), conflictData?.revision ?? action?.revision.

### Tests à implémenter
Reprendre le test two sessions de web/tests/e2e/ui.test.ts. Après Remote, actualiser la liste de la seconde session sans démonter le formulaire, attendre Edit Remote puis l’activer avant Save Action.

Intercepter If-Match dans les deux sessions et vérifier la valeur initiale, y compris après actualisation de la liste. Relire le serveur avant et après reprise.

- [ ] Garder la révision initiale jusqu’à reprise explicite. Vérifier 412, Remote intact, brouillon conservé puis reprise volontaire réussie. Couvrir un second clic sans changement distant.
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

Conserver tous les tests actifs et livrer les tests avec la correction. Consigner les résultats avant et après et les limites sans modifier l’audit. Après validation et relecture indépendante par qa_navigation, renommer en `task-018-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Documenter la resélection et la reprise après conflit dans `docs/guides/gestion-projets-actions.md` si nécessaire.

# Tâche #027 - Story #001 : Écarter le projet principal des cibles de liaison

## Objectif
Depuis un contexte secondaire, proposer uniquement des cibles distinctes du contexte et du projet principal (critère 3).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M19
- Fiche : [M19](../validation/2026-12-20-1405-494158b/M19.md) · P3 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
La tâche 022 protège le serveur. Filtrer les options dans l’interface en conservant la protection serveur et les parcours clavier. Empêcher la soumission d’une sélection devenue invalide. Si aucune cible ne reste, indiquer ce cas et permettre de quitter le panneau sans perdre le brouillon.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx | Adapter | Adapter otherProjects et la confirmation de liaison sans modifier le modèle généré. |
| web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios ci-dessous sur données isolées. |

### Signatures / Structures
Comparer ProjectDTO.id à projectId et action?.primaryProjectId (web/src/generated/models/ActionDTO.ts). Garder actionApi.apiV1ActionsIdProjectLinksPost et If-Match.

### Tests à implémenter
- [ ] Créer A, B, C et une action principale de A liée à B. Depuis B, ouvrir au clavier, vérifier A et B absents, C disponible. Comparer depuis A, vérifier A absent. Confirmer C et retrouver le même UUID une seule fois après rechargement dans C.
- [ ] Avec A et B seuls depuis B, contrôler l’absence de cible, de POST invalide et de perte de saisie. À 320 px vérifier Tab, Maj+Tab, flèches, Entrée et retour du focus après annulation. Conserver le test de refus 403.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Maintenir toutes les assertions existantes.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre preuves avant et après, fichiers concernés et limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-027-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter la sélection depuis un contexte secondaire dans `docs/guides/gestion-projets-actions.md`.

# Tâche #031 - Story #001 : Écarter les transitions impossibles d’une action terminée ou annulée

## Objectif
Permettre de renommer une action terminale sans proposer sa réouverture (critère 2).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M23
- Fiche : [M23](../validation/2026-12-20-1514-494158b/M23.md) · P3 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
Caractériser d’abord le cas dans ActionForm. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, limiter la correction à l’interface et conserver le contrat, le client généré et les protections du serveur.

Aligner les choix sur ActionState.canTransitionTo dans src/main/java/org/jaalon/iacockpit/action/ActionState.java. Utiliser l’état confirmé comme base, y compris après un conflit. Préserver le brouillon et signaler un choix devenu impossible. Exiger une décision explicite avant tout nouvel envoi.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx | Adapter | Permettre de renommer une action terminale sans proposer sa réouverture (critère 2). |
| web/tests/action-form.test.tsx et web/tests/conflict.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Utiliser conflictData?.state ?? target.state et les valeurs de ActionState. Garder actionApi.apiV1ActionsIdPatch, actionPatchRequest et ifMatch fondé sur la révision confirmée.

### Tests à implémenter
- [ ] Pour COMPLETED puis CANCELLED, exclure toute autre option. Renommer au clavier sous Chromium, recharger et vérifier UUID, titre et état. Depuis OPEN, conserver IN_PROGRESS, COMPLETED et CANCELLED. Vérifier aussi le retour de IN_PROGRESS à OPEN.
- [ ] Simuler un 412 après passage concurrent à un état terminal. Vérifier le titre du brouillon, l’absence de PATCH automatique ou de réouverture et le renommage explicite sur la nouvelle révision.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Ne supprimer ni désactiver aucun test et conserver les références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre les assertions avant et après, le rapport Chromium, les fichiers concernés et les limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-031-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter les choix après clôture ou conflit dans `docs/guides/gestion-projets-actions.md`.

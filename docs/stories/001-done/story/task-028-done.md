# Tâche #028 - Story #001 : Reprendre une création après perte de réponse

## Objectif
Éviter de créer deux projets ou deux actions lors de la reprise du même envoi incertain (critère 5).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M20
- Fiche : [M20](../validation/2026-12-20-1514-494158b/M20.md) · P1 · à confirmer
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
Caractériser d’abord le cas dans ProjectList et ActionForm. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, limiter la correction à l’interface et conserver le contrat, le client généré et les protections du serveur.

Suivre le modèle de clé de ProjectEditor. Dans chaque formulaire, associer la clé au contenu soumis et à sa cible. Conserver cette clé après une réponse perdue tant que la commande reste identique. Après succès, oublier la clé et actualiser les listes. Ne jamais annoncer le succès avant confirmation.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectList.tsx et web/src/components/ActionForm.tsx | Adapter | Éviter de créer deux projets ou deux actions lors de la reprise du même envoi incertain (critère 5). |
| web/tests/components.test.tsx et web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Conserver generateIdempotencyKey(), projectApi.apiV1ProjectsPost({ idempotencyKey, projectCreateRequest: { name } }) et actionApi.apiV1ActionsPost({ idempotencyKey, actionCreateRequest: { title, primaryProjectId } }).

### Tests à implémenter
- [ ] Pour chaque formulaire, simuler une coupure, conserver le brouillon puis renvoyer sans modification. Vérifier la même clé. Modifier le contenu ou la cible, puis recommencer après un succès même à contenu identique. Exiger une clé neuve pour chaque commande distincte.
- [ ] Sous Chromium, laisser le premier POST aboutir via route.fetch(), relever l’UUID puis interrompre la réponse au navigateur. Renvoyer le même formulaire, comparer clés et UUID, recharger et compter un seul objet pour chaque scénario.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Ne supprimer ni désactiver aucun test et conserver les références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre les assertions avant et après, le rapport Chromium, les fichiers concernés et les limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-028-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter la reprise dans le même formulaire dans `docs/guides/gestion-projets-actions.md`.

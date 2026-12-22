# Tâche #029 - Story #001 : Protéger la saisie pendant la création du projet

## Objectif
Éviter qu’un succès tardif efface le nom du prochain projet (critère 1).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M21
- Fiche : [M21](../validation/2026-12-20-1514-494158b/M21.md) · P2 · à corriger
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune

## Prompt
Caractériser d’abord le cas dans ProjectList. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, limiter la correction à l’interface et conserver le contrat, le client généré et les protections du serveur.

Pendant la création de A, préserver toute nouvelle saisie B ou verrouiller explicitement le champ jusqu’à la réponse. Écarter toute soumission concurrente, y compris via Entrée. Effacer uniquement la saisie confirmée et conserver la saisie courante en cas de refus.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectList.tsx | Adapter | Éviter qu’un succès tardif efface le nom du prochain projet (critère 1). |
| web/tests/components.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Automatiser les scénarios sur données isolées. |

### Signatures / Structures
Comparer newProjectName au nom soumis à createProjectMutation.mutate(name). Utiliser isPending et les variables de onSuccess si le champ reste éditable. Garder projectApi.apiV1ProjectsPost.

### Tests à implémenter
- [ ] Différer le POST de A, tenter de saisir B puis valider à nouveau. Vérifier un seul POST pour A et aucune confirmation anticipée. Au succès, B subsiste ou la saisie était explicitement bloquée. Sans nouvelle saisie, le champ se vide.
- [ ] Répéter au clavier sous Chromium avec un refus 403. Vérifier la valeur conservée, le message d’erreur, l’absence de création affichée et le retour à un champ utilisable.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec la pile E2E isolée du dépôt. Ne supprimer ni désactiver aucun test et conserver les références visuelles.

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Joindre les assertions avant et après, le rapport Chromium, les fichiers concernés et les limites. Après validation et relecture indépendante par qa_navigation, renommer le prompt en `task-029-done.md`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter la disponibilité du champ pendant une création dans `docs/guides/gestion-projets-actions.md`.

# Tâche #063 - Story #001 : Modifier un projet dont le nom contient des caractères Unicode supplémentaires

## Objectif
Permettre de modifier la description sans raccourcir un nom valide et accepter en édition jusqu’à 255 points de code Unicode.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md), C1, C5 et C6
- Constats : M39
- Fiche : [M39](../validation/20261221-200215-a9341fc/M39.md) - P1
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Référence a9341fc avec changements locaux, [seuils du cycle 014](../cycles/014/qualite.md). Le serveur utilise déjà CodePointLength dans ProjectCreateRequest et ProjectPatchRequest.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français, les libellés existants et les historiques.

Caractériser le blocage avant correction dans le composant puis sur Chromium isolé. Si la reproduction infirme le constat, restituer les preuves sans changement produit. Sinon, corriger uniquement la validation de l’éditeur. Préserver la création, le serveur, OpenAPI, le client généré et les références visuelles.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectEditor.tsx | Modifier si confirmé | Corriger validName et la restriction native de #edit-name. |
| web/tests/project-editor.test.tsx | Créer | Tester les bornes, le brouillon et la mutation avec Vitest et Testing Library. |
| web/tests/e2e/workflow.test.ts | Compléter | Vérifier la saisie réelle, la sauvegarde et la relecture. |

### Signatures / Structures
Dans `ProjectEditor({ project, onDraftChange }: Props)`, conserver le contrôle du nom non blanc par `trim()` et mesurer le nom brut avec `Array.from(draft.name).length` après vérification de sa présence. Retirer `maxLength={255}` qui compte les unités UTF-16. Ne jamais tronquer ni normaliser le brouillon. Garder required, aria-invalid, l’alerte, les gardes de soumission et le calcul des seuls champs modifiés. Préserver `projectApi.apiV1ProjectsIdPatch(request)` avec `ApiV1ProjectsIdPatchRequest`, la clé d’idempotence et la révision initiale entre guillemets dans ifMatch.

### Tests à implémenter
1. Partir d’un projet avec identifiant, statut, révision et nom de 128 fois U+1F680. Vérifier les 256 unités UTF-16. Ouvrir Edit Project, modifier uniquement Project description et vérifier que Save Project devient actif. Retarder la réponse, constater un seul PATCH sur le bon identifiant avec If-Match attendu et uniquement la description dans le corps. Vérifier Saving project... sans Project saved. avant confirmation, puis le succès et le retour du focus. Préserver les tests de conflit 412 et la conservation du brouillon en échec.
2. Saisir puis coller des noms de 255 et 256 points de code, dont des caractères supplémentaires et un cas mixte. Vérifier la valeur intégrale dans le champ et le nom exact envoyé à 255. Pour 256, un nom vide ou uniquement des espaces, exiger aria-invalid, alerte, bouton désactivé et aucune mutation même à la soumission au clavier. Corriger le nom et vérifier la reprise.
3. Dans Chromium, créer le projet de 128 caractères supplémentaires via Project Name, le sélectionner, enregistrer la description puis recharger et resélectionner. Vérifier même identifiant, nom intact et nouvelle description. Contrôler aussi les bornes par saisie réelle pour détecter toute troncature native.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Node, npm et les dépendances verrouillées installées, exécuter `npm.cmd --prefix web test -- tests/project-editor.test.tsx` avant et après correction. Joindre l’échec initial attendu et le résultat final. Exécuter ensuite en série `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test` et `npm.cmd --prefix web run build`. Coordonner avec qa_execution et Docker la pile isolée sans publication via `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Respecter quinze minutes par mission.

Exiger sur l’état corrigé les codes 0, les 31 scénarios Chromium existants et les ajouts verts sans omission, instabilité, suppression ni régression. Zéro erreur et zéro avertissement, faibles inclus, sans exclusion. Joindre les traces Chromium et l’export complet IntelliJ Project Default en distinguant diagnostics ciblés et bilan global de la story. Renommer en `task-063-done.md` uniquement après validation des critères, tests verts et relecture indépendante.

### Documentation
Consigner les résultats et limites dans le reçu. À la livraison validée, transmettre à story-docs pour le guide 001 et le journal des changements la possibilité de modifier la description sans renommer le projet et la limite de 255 points de code en édition. Aucun changement d’API ni exemple HTTP requis.

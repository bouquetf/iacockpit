# Tâche #010 - Story #001 : Reprendre une édition après un conflit de révision

## Objectif

Afficher la version confirmée et conserver le brouillon. Permettre une reprise explicite avec révision actualisée, sans écrasement automatique.

## Contexte

- [Story #001](../story.md) · [Fiche M02](../validation/2026-12-20-1110-494158b/M02.md) · P1
- Constats : M02
- Dépend de : Tâche #004
- Responsable : `fix_contrat` · Relecture : `qa_regression`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Charger une action dans deux sessions. Enregistrer Remote dans la première, puis My draft dans la seconde. Le 412 vide préserve les valeurs mais l’alerte ne montre pas Remote.

## Prompt

Sur 412, afficher un message accessible et les valeurs confirmées à côté du brouillon. Si la réponse est vide, relire la ressource autorisée via le client typé. Gérer aussi l’échec de cette lecture. Ne jamais écraser ou renvoyer automatiquement le brouillon.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/src/components/ActionForm.tsx` | Examiner et adapter | ActionForm.tsx et son contrat avec les appelants |
| `web/src/components/ProjectDetail.tsx` | Examiner et adapter | ProjectDetail.tsx et son contrat avec les appelants |
| `web/tests/e2e/ui.test.ts` | Compléter | Parcours sur application empaquetée |
| `web/tests/conflict.test.tsx` | Compléter | États intermédiaires et erreurs simulées |

### Signatures / Structures

Conserver séparément le brouillon, le DTO confirmé et sa révision. Proposer une reprise volontaire avec le nouvel If-Match et une nouvelle clé. Vérifier le contrat réel GET et PATCH.

### Tests à implémenter

Deux sessions modifient la même action. Confirmer le 412, la persistance de Remote et de My draft, puis une reprise réussie. Couvrir réponse vide, panne réseau et absence de succès anticipé.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-010.md` en `task-010-done.md` et `task-010-examples.http` en `task-010-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser la résolution explicite du conflit.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-010-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

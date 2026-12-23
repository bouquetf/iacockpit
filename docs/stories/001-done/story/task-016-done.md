# Tâche #016 - Story #001 : Supprimer la référence à une icône absente

## Objectif

Utiliser une icône livrée ou retirer la référence obsolète.

## Contexte

- [Story #001](../story.md) · [Fiche M08](../validation/2026-12-20-1110-494158b/M08.md) · P2
- Constats : M08
- Dépend de : Tâche #004
- Responsable : `fix_interface` · Relecture : `qa_navigation`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Charger la page sur la version empaquetée et inspecter les requêtes. GET /vite.svg a retourné 404.

## Prompt

Vérifier la ressource demandée dans le HTML empaqueté. Retirer la référence Vite obsolète ou servir une icône du projet. Ne pas ajouter de dépendance externe.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/index.html` | Examiner et adapter | index.html et son contrat avec les appelants |
| `web/tests/e2e/ui.test.ts` | Compléter | Parcours sur application empaquetée |

### Signatures / Structures

Vérifier le lien rel=icon et les ressources statiques du build Vite livré par Quarkus.

### Tests à implémenter

Contrôler le document servi à froid puis après rechargement. Vérifier la réponse de toute icône explicitement déclarée et l’absence de requête /vite.svg en erreur.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-016.md` en `task-016-done.md`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser la vérification des ressources dans la version empaquetée.

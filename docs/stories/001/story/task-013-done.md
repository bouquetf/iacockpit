# Tâche #013 - Story #001 : Rendre le lint reproductible

## Objectif

Déclarer une configuration et les dépendances compatibles React et TypeScript. Ne pas masquer les diagnostics par des exclusions générales.

## Contexte

- [Story #001](../story.md) · [Fiche M09](../validation/2026-12-20-1110-494158b/M09.md) · P1
- Constats : M09
- Dépend de : Tâche #004
- Responsable : `fix_outillage` · Relecture : `qa_statique`
- Alignement sur la tâche #004, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Depuis la racine, npm.cmd --prefix web run lint renvoie 1 avant analyse. ESLint manque dans les dépendances locales.

## Prompt

Choisir une configuration ESLint compatible avec le verrou, React et TypeScript. Déclarer les dépendances de développement locales, ajouter une configuration explicite, corriger les diagnostics imputables aux sources maintenues et documenter le traitement des fichiers générés.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/package.json` | Examiner et adapter | package.json et son contrat avec les appelants |
| `web/package-lock.json` | Examiner et adapter | package-lock.json et son contrat avec les appelants |
| `web/eslint.config.js` | Créer si adapté à la version retenue | Règles React et TypeScript |

### Signatures / Structures

Conserver npm run lint avec seuil zéro avertissement. Vérifier la détection des fichiers .ts et .tsx sans dépendre d’outils globaux.

### Tests à implémenter

Dans une copie isolée, installer par npm ci puis vérifier qu’une faute temporaire déclenche un code non nul et que la copie propre passe. Aucun assouplissement global des règles.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Lancer les commandes dans une copie isolée pour préserver les dépendances de travail.

```powershell
npm.cmd --prefix web ci
npm.cmd --prefix web run lint
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-013.md` en `task-013-done.md`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser l’installation et le contrôle lint dans un environnement propre.

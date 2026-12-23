# Tâche 013 — Validée

fix_outillage / qa_statique

Lint absent puis 8 diagnostics corrigés. Copie isolée npm ci, sondes TS et TSX code 1, version propre verte dont 11 Vitest. Relecture favorable. Installation locale npm install --no-save --ignore-scripts sans changement du verrou, lint vert. Audit npm séparé code 1, 7 alertes préexistantes hors ESLint dont 2 hors dev, build/validation/audit013.json.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/package-lock.json
- web/package.json
- web/src/components/ActionForm.tsx
- web/src/components/ProjectList.tsx
- web/tests/action-form.test.tsx
- web/tests/components.test.tsx
- web/eslint.config.js

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web ci
npm.cmd --prefix web run lint
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
~~~
- task-013-done.md

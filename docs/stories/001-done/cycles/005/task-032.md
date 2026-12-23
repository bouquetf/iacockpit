# Tâche 032 — Validée

fix_interface / qa_navigation

Avant, 33/34 Vitest, le rappel différé déplace le focus après saisie. Après, focus synchrone, 34 Vitest et 27 Chromium sans relance (build/validation/iac-ui-73c1447c6bef). Accès direct et Tab sur les deux états terminaux, un PATCH de renommage 200, UUID et état conservés. Relecture favorable sur pièces sous réserve des quatre codes 0 confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ProjectDetail.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-032-done.md

# Tâche 010 — Validée

fix_contrat / qa_regression

Absence de version distante reproduite. 412 vide puis GET 200, brouillon conservé, reprise volontaire avec révision et clé actualisées. Vitest 11, Chromium 13. Après incident clavier initial 6900b9b7fdd6, remontée synchrone de la saisie et relecture favorable. build/validation/iac-ui-eb5d5b0ba68d/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/src/components/ProjectDetail.tsx
- web/tests/conflict.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-010-examples-done.http
- task-010-done.md

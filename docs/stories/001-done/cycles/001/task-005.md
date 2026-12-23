# Tâche 005 — Validée

fix_interface / qa_navigation

Deux échecs Vitest reproduits avant correction. Le changement de projet protège le brouillon et les réponses tardives. 6 Vitest et 11 Chromium réussis, clavier et pointeur à 390 px, Alpha inchangé. Relecture favorable, variante large non rejouée. Rapport build/validation/iac-ui-4a6987351f11/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/App.tsx
- web/src/components/ActionForm.tsx
- web/src/components/ProjectDetail.tsx
- web/tests/components.test.tsx
- web/tests/e2e/workflow.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-005-done.md

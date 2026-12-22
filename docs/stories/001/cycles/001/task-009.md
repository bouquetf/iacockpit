# Tâche 009 — Validée

fix_interface / qa_metier

Bouton absent reproduit par Vitest avant correction. Édition nom, statut et description, annulation et refus testés. 9 Vitest dont conflit simulé, 12 Chromium dont renommage clavier et UUID stable. Relecture favorable. build/validation/iac-ui-0b9d472cbaab/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/App.tsx
- web/src/components/ProjectDetail.tsx
- web/tests/components.test.tsx
- web/tests/e2e/workflow.test.ts
- web/src/components/ProjectEditor.tsx

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-009-examples-done.http
- task-009-done.md

# Tâche 019 — Validée

fix_interface / qa_navigation

Avant, échec Vitest avec POST malgré annulation et perte du brouillon. Après, abandon explicite, saisie protégée pendant la liaison et si échec (simulé). 15 Vitest, 17 Chromium dont parcours clavier sans PATCH parasite, build/validation/iac-ui-49b2b14abf10. Relecture favorable sous condition des cinq codes verts vérifiée, sans rejeu manuel au pointeur.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/src/components/ProjectDetail.tsx
- web/tests/action-form.test.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-019-done.md

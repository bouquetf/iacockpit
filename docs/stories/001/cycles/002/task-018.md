# Tâche 018 — Validée

fix_interface / qa_navigation

Avant, échec Vitest et écrasement HTTP 200 vérifié après ajustement du test de visibilité (build/validation/iac-ui-090d5edeca7e-refresh). Après, révision initiale conservée, 412, Remote et brouillon intacts, reprise volontaire 200. 13 Vitest et 16 Chromium sans omission (build/validation/iac-ui-aac3cf089795). Relecture indépendante favorable sur rapports, sans rejeu manuel étroit.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/tests/action-form.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-018-done.md

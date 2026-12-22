# Tâche 027 — Validée

fix_interface / qa_navigation

Avant, échec Vitest avec projet principal proposé et cible retirée confirmable. Après, 18 Vitest. Premier E2E 18/19 (iac-ui-ef599d5a2a2f), attente du focus d’édition avant ouverture ajoutée au test. 19 Chromium (build/validation/iac-ui-b32bfd7d210d). Liste de projets simulée, liaison et relecture serveur réelles. Navigation à 320 px et UUID unique. Relecture favorable sur pièces sous réserve des codes npm confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/tests/action-form.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-027-done.md

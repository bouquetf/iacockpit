# Tâche 011 — Validée

fix_accessibilite / qa_accessibilite

BODY après 204 reproduit et contraste insuffisant dans iac-ui-b3b066be2d8d. Retour du focus clavier à 320 px après succès, annulation et refus 403 simulé. 11 Vitest et 14 Chromium. Relecture favorable, annonces vocales non vérifiées. build/validation/iac-ui-8464c4170e2f/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/src/components/ProjectDetail.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-011-done.md

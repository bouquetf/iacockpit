# Tâche 016 — Validée

fix_interface / qa_navigation

404 reproduites au chargement et rechargement. Icône locale servie 200, 12 Vitest et 16 Chromium. Relecture favorable et codes confirmés. build/validation/iac-ui-f7cf50ca1590/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/index.html
- web/tests/e2e/ui.test.ts
- web/public/cockpit.svg

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-016-done.md

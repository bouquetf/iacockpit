# Tâche 012 — Validée

fix_accessibilite / qa_accessibilite

De 499 à 320 px à texte doublé sur petit écran. Huit combinaisons vérifiées, 11 Vitest et 15 Chromium. Zoom natif vérifié séparément sur données simulées par le réalisateur. Relecture favorable, codes confirmés. build/validation/iac-ui-b2cd2b0c7794/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ProjectDetail.tsx
- web/src/index.css
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-012-done.md

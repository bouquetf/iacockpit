# Tâche 039 — Validée

fix_interface / qa_navigation

Avant, échec Vitest ciblé concurrent transfer, C restait proposé au lieu de A après 412. Après, 39 Vitest, 29 Chromium (build/validation/iac-ui-75d8f4678ac5). Parcours clavier 320 px sans focus forcé, liste figée et stockage réel. Refus 412, relecture 200, annulation et brouillon conservé puis choix explicite A et un seul POST 204. UUID unique par projet après rechargement. Relecture favorable sur pièces sous réserve des codes npm confirmés. Pas de lecteur d’écran.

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
- task-039-done.md

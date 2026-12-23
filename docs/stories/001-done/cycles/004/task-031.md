# Tâche 031 — Validée

fix_interface / qa_navigation

Avant, 4 échecs sur 15 tests ciblés, choix impossibles et absence d’avertissement. Après, statut terminal verrouillé, titre conservé et reprise explicite après 412 simulé. 33 Vitest et 25 Chromium par passage (build/validation/iac-ui-ae685325ba47 et version finale iac-ui-45747c6f5d7b, attente du statut par UUID). Relecture favorable sur pièces sans contrôle manuel au pointeur.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/tests/action-form.test.tsx
- web/tests/conflict.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-031-done.md

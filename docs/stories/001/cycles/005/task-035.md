# Tâche 035 — Validée

fix_interface / qa_navigation

Avant, npm.cmd --prefix web test -- tests/components.test.tsx -t "link-only" code 1, absence de confirmation sur 503 et 403. Après, 2/2 code 0, choix protégé et cible revalidée. Erreurs de liste simulées, retrait de Beta couvert sous Vitest. 36 Vitest, 28 Chromium (build/validation/iac-ui-460412424bda). Relecture sans rejeu manuel étroit, favorable sous réserve des codes 0 et du résultat initial confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-035-done.md

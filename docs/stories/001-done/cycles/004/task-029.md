# Tâche 029 — Validée

fix_interface / qa_navigation

Champ déjà verrouillé par 028. Tests seuls pour confirmer un seul POST, effacement à confirmation et reprise clavier après refus 403 simulé avec le nom intact. 22 Vitest et 22 Chromium (build/validation/iac-ui-1272c8ca0941). Relecture indépendante sur pièces favorable sous réserve des quatre codes 0 confirmés.

## Fichiers
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-029-done.md

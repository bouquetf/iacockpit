# Tâche 028 — Validée

fix_interface / qa_navigation

Avant, échec Vitest et 19/21 Chromium (build/validation/iac-ui-0bbf11ae30e6), deux objets et deux UUID dans les deux scénarios. Après, même clé et même UUID sur reprise identique, une seule entrée. Clé en mémoire dans le formulaire actif uniquement. Verrou du nom pendant envoi à contrôler en 029. 21 Vitest et 21 Chromium (build/validation/iac-ui-4a1eee2a921c). Relecture indépendante favorable sur rapports.

## Fichiers
- web/src/components/ActionForm.tsx
- web/src/components/ProjectList.tsx
- web/tests/action-form.test.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-028-done.md

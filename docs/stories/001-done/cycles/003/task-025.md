# Tâche 025 — Validée

fix_interface / qa_navigation

Avant, échec Vitest ciblé, le 403 simulé affichait une liste vide. Après, alerte et relance clavier sur 503 simulé, sans écriture ni perte du brouillon, une seule action. 17 Vitest et 18 Chromium (build/validation/iac-ui-12b0ff759344). Relecture sur rapports sans rejeu manuel à deux largeurs, favorable sous condition des quatre codes 0 confirmés.

## Fichiers
- web/src/components/ProjectDetail.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-025-done.md

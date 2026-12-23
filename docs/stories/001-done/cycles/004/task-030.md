# Tâche 030 — Validée

fix_interface / qa_navigation

Avant, 5 nouveaux tests en échec sur panne, refus et données en cache. Après, 27 Vitest et 23 Chromium (build/validation/iac-ui-cb280ec458fb). Refus et pannes simulés, alertes et reprise clavier, UUID et deux brouillons préservés sans écriture. Focus positionné avant Tab pour la fiche. Relecture favorable sur pièces sous réserve des quatre codes 0 confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/src/components/ActionForm.tsx
- web/src/components/ProjectDetail.tsx
- web/src/components/ProjectList.tsx
- web/tests/components.test.tsx
- web/tests/e2e/ui.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-030-done.md

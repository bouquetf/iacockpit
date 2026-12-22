# Reproduction de M39

Extrait de la console restitué par editor sur la version initiale de web/tests/project-editor.test.tsx. Le premier lancement de `npm.cmd --prefix web test -- tests/project-editor.test.tsx` a été empêché par spawn EPERM. Relance effective avec Vitest 4.1.12, code 1.

```text
Warning: An update to ProjectEditor inside a test was not wrapped in act(...).
 ❯ tests/project-editor.test.tsx:68:18
     68|     expect(name).toHaveValue(invalid)
       |                  ^
 Test Files  1 failed (1)
      Tests  3 failed (3)
   Start at  20:17:51
   Duration  2.21s (transform 70ms, setup 112ms, import 420ms, tests 833ms, environment 667ms)
```

Valeur mixte tronquée. Le détail des deux autres échecs n’est pas disponible dans la sortie initiale tronquée. Le test Chromium indépendant échoue sur le bouton désactivé (build/validation/ui015red.log, iac-ui-a3ac873f623e). Les ajustements de synchronisation React dans les tests sont compris dans le passage final.

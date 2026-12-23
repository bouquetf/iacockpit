# Tâche 062 — ouverte

Sur a9341fc, color62 (fix_accessibilite) a modifié le fond de button.ghost:hover dans web/src/index.css et ajouté un parcours dans web/tests/e2e/ui.test.ts. ic62 (qa_increment) et rc62 (qa_accessibilite) favorables. `node build/validation/color013/probe.mjs` en modes before, red et after, codes 0, 1 attendu et 0. Captures PNG et mesures JSON à 320 et 1280 px. Texte #0f62fe sur blanc 5,00174 au repos, sur #e5edff 4,26084 puis sur #f0f5ff 4,57541 au survol. Bouton de 104 × 48 px sans coupure. Clavier vérifié jusqu’à Edit Project, champ Name, annulation et retour au déclencheur avec focus visible.

`npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` codes 0 sans avertissement ESLint. `npm.cmd --prefix web test` code 1 sur EPERM puis 0 après autorisation, 47 succès. Journaux color013. Voir le [passage intégré](suivi.md) réussi. Aucun diagnostic à la volée, confirmation par le profil complet encore attendue.

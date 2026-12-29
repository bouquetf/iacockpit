# Tâche 007 — B10, cycle 003

Le 28 décembre 2026, de 23 h 03 à 23 h 22 environ, sur `story/070`, base `9a7b13e6b45c4e80c31c3ef6788a1855d1164934`, candidat local `c229e5d3fa811a971fd6a90eb9a54bf6ad270263eba83d892b16e0e5a47aa963`. JDK 25. Prompt vérifié au plan. Aucun changement de contrat HTTP ni de référence visuelle.

L’auteur a737 (fix_accessibilite) a modifié `web/src/components/ActionForm.tsx`, `web/tests/action-form.test.tsx` et `web/tests/e2e/ui.test.ts`. Les relecteurs r737 et r737ui (qa_accessibilite) ainsi que i737 (qa_increment) ont donné un avis favorable dans leur périmètre. La coordination a lancé les suites. Les preuves locales sont dans `build/070/c3/a737`, notamment `web.diff`, `web-sha256.json` et `link-focus.json`.

## Résultats

- NFR-C-006 et NFR-C-008. L’échec de la mutation peut précéder le montage de l’alerte. Le test séparant les deux rendus échoue avant correction, avec le focus sur « Confirm Link ». L’effet tient désormais compte de la présence du message. Le succès direct ne provoque aucun déplacement parasite. Dans Chromium à 320 × 800, la réponse 204 a été perdue côté client. Le focus est passé du bouton à l’alerte et y est resté. La sélection est conservée. Six Tab puis Entrée sur « Confirm Link » réessaient avec la même cible, la même clé non vide et le même If-Match. Le deuxième 204 retire l’alerte, affiche « Action linked to the selected project. » et transfère le focus à « Create New Action ». Après actualisation, une seule occurrence et une seule révision supplémentaire.
- NFR-C-007. Aucun assouplissement des contrôles de promotion. Le parcours isolé valide la correction 007. La qualification des paquets exacts appartient à 004 et demeure obligatoire. Le rapporteur du paquet ne conserve pas actuellement la pièce locale `link-focus`. Ne pas transférer cette preuve à un autre paquet.
- Limites de B10. Les boutons initiaux sont ciblés au clavier. Le parcours complet par Tab depuis le chargement, les autres largeurs et l’annonce par lecteur d’écran ne sont pas établis par ce cas. Transmettre à story-docs après GO le comportement de reprise au clavier décrit ci-dessus.

## Commandes et preuves

- `npm.cmd --prefix web test -- tests/action-form.test.tsx` avant et après correction, codes 1 puis 0, 15/16 puis 16/16, journaux `regression-before.log` et `regression-after.log`.
- `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`, codes 0 sur la base isolée et le candidat, aucun diagnostic. Journaux `check.log` et `lint.log` dans `build/070/c3/web-reference` et `build/070/c3/a737`. `npm.cmd --prefix web test`, code 0, 98 tests dans 13 fichiers.
- `python -B build/070/c3/check.py a737 fast`, code 0, 244 liens et 52 tests. `python -B tools/workflow.py --story 070` et contrôle des missions réussis. Correspondance NFR historique vérifiée manuellement.
- `web/scripts/validate-ui.ps1`. Première invocation interrompue sans rapport, sortie Docker traitée comme erreur PowerShell. Nouvelle invocation dans un processus isolé avec capture des flux, code 0, 48/48 sans cas ignoré ni instable. `ui2.log` et `build/validation/iac-ui-cca310a6db54/results.json`, SHA-256 `31e42862e46e9e81233c71577ac0320c5dccaf2a45a9659836638d6929e2753f`. Diagnostic expurgé et empreintes vérifiés par r737ui.

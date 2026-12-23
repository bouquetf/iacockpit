# Tâche 064 — ouverte

Sur a9341fc, réalisation space16 et reprise retry64 (fix_interface), rev64 puis check64 (qa_navigation). ui16, measure16 et finalui16 (qa_execution) sur trois états distincts. De 22 h 49 à 23 h 08, missions individuelles de moins de quinze minutes. Voir le [suivi](suivi.md) pour le premier échec technique et la décision utilisateur. `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` code 1, puis 0 et 0, journaux build/validation/ui016.log, ui016measure.log et ui016final.log. Aucun remplacement de référence.

| Nom | Avant (iac-ui-3ab9484367c5, 36/36) | Après (iac-ui-3d733e77b016, 37/37) |
|---|---|---|
| U+00A0 | 201, bouton au nom blanc, modification bloquée sans PATCH | Refus local sans POST. Le projet existant créé par API jetable est identifiable par UUID. Renommage requis avec conservation du brouillon, un PATCH 200 après correction. |
| U+0020 | 400, aucun ajout | Refus local sans POST |
| Alpha | 201, PATCH 200 | Même résultat |
| Alpha suivi de U+00A0 puis Beta | 201, PATCH 200 | Même résultat, espace interne et nom accessible exacts |

Relecture après rechargement et resélection, même UUID, révision 0 à 1 après sauvegarde. Changements web/src/components/ProjectList.tsx et ProjectEditor.tsx, web/tests/components.test.tsx, project-editor.test.tsx et e2e/workflow.test.ts. Aucun changement de contrat, de serveur ou de données existantes. Revue indépendante favorable. Tests M40 au clavier sur écran large, pas de mesure dédiée à 390 px. Six contrôles axe sans violation ni résultat incomplet, 37 traces, aucune omission ou instabilité, nettoyage confirmé.

`npm.cmd --prefix web test -- tests/components.test.tsx tests/project-editor.test.tsx` code 1 au lancement EPERM puis 0, 30 tests avant, 32 après. Même préfixe run check, run lint, test et run build codes 0, 69 puis 71 tests sur neuf fichiers, journaux space016-* et fix016-*. Les cinq contrôles get_file_problems errorsOnly=false après correction sont vierges (ide016/fixed.json). Export global Project Default antérieur aux cinq modifications. Pas de renommage.

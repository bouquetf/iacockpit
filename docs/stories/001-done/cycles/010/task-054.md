# 054 — Persistance visible

Sur a9341fc avec état local, ident (fix_interface) a modifié uniquement web/tests/e2e/workflow.test.ts. Les missions inc54 (qa_increment) et r54 (qa_couverture) valident le contrôle des quatre UUID visibles, des statuts IN_PROGRESS et OPEN, et de la présence unique de chaque action après liaison et recharge.

Sur copie, `node build/validation/ident010/probe.cjs` acceptait trois pages simulées avant la modification (code 0). Le nouveau test accepte le témoin et rejette les deux pages présentant un UUID masqué ou le second statut altéré (code 1 attendu). Voir before.txt et after.txt dans le même dossier. Ce contrôle ne remplace pas le test sur pile réelle.

Depuis la racine, `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test` (44/44) et `npm.cmd --prefix web run build` ont rendu 0. Journaux web010 dans build/validation. Vérifier le rapport Chromium commun et la preuve de profil avant clôture.

La suite web finale web010b comporte 45 tests réussis. Le scénario de persistance réussit sur la pile réelle iac-ui-282ca518eee5. Le défaut d’isolation dans ui.test.ts et le profil complet restent à traiter.

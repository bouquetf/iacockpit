# 005 — Retour à une paire publiée

Série 003 du 28 décembre 2026, 21 h 35 à 21 h 51, story/070 sur 9a7b13e6b45c4e80c31c3ef6788a1855d1164934, JDK 25.0.5.1. Candidat relu 1df3194f2c6ef49a1e7511a5ba35e9e8ea793aca56c960674bffa3f50b5daa0f. Prompt inchangé task-005-done.md. Diff et empreintes privés dans build/070/c3/a735 et a735b (a735.diff, before.json, after.json, a735b.diff, sha256.json). Sous ci, registry.py, deployment.py, promotion.py, test_ci.py, test_sync.py et test_deployment.py. Aucune modification du cluster.

## Résultats

- NFR-C-002 et NFR-C-003. Huit notifications simultanées du retour à A doivent réserver une seule tentative. Migration SQLite v6 vers v7 et comparaison sous BEGIN IMMEDIATE. Observé une seule admission, sans parent, y compris si la réponse se perd. Les plafonds d'exécution Jenkins seront mesurés en 004, séparément des admissions.
- NFR-C-006. Une répétition doit rester sans effet, un retour après changement doit créer une tentative. Avant 1, 2, 2, 2, après 1, 2, 2, 3. Voir a735/probe-before.log et probe-after.log. Retour 9eaabad6685343148a3cb71341d10161, relance liée 79283e09b1c849d8a495162430ed8015. Git synthétique, redémarrage, même garantie à source variable. Une relance synchronisée vérifie les pointes et compte comme observation. Une relance historique locale conserve son parent sans déplacer l'observation automatique.
- NFR-C-007. L'ancien accord ne doit plus autoriser le paquet. Avant PASS, après BLOCKED pour les deux tentatives dépassées, substitution refusée, dernière TEST saine conservée et PASS propre à a6b57fb2dcca451492d645161405fd6a (a735/stale-before.log, decisions.log). Runtime simulé.

## Contrôles et limites

story_realisation a735 puis reprise a735b. r735 (qa_robustesse) et i735 (qa_increment) ont détecté le cas B, A, relance B entre scans puis A malgré 71 tests verts. Avant reprise, admission omise, PASS indu et demande PENDING. Après reprise, nouvel A sans parent et refus avant mise en file. Voir a735b/red-all.log (1), green.log (0, cinq tests) et README.md. r735b et i735b favorables, six régressions rejouées indépendamment. Conception ciblée, anglais, aucun test affaibli.

- python -B -m unittest ci.test_ci.MonitorTest ci.test_sync (005bunit.log, 52, code 0)
- python -B -m unittest ci.test_deployment.DeploymentTests (005bdeploy.log, 22, code 0)
- python -B -m unittest ci.test_sync ci.test_ci.MonitorTest ci.test_broker.PromotionTests.test_source_only_exemption_never_waives_inspection (r735b.log, 53, code 0)
- git diff --check, python -B tools/workflow.py --story 070 et contrôle des missions, code 0. 243 liens au premier passage. Avertissement historique de correspondance NFR, suivi manuel. Pas de nouvelle erreur observée. Inspection IDE et verdict global hors de ce reçu.

Réserve commune aux relectures. Sur SQLite en mémoire avec 100 000 lignes intercalées, SCAN attempts en 4,5 à 5,7 ms par recherche de branche rare avec instrumentation. Index complet expérimental en mémoire seulement, moins de 0,01 ms (scan.py et scan.log). Aucun dépassement de seuil constaté. Le mode de synchronisation courant s'applique à l'historique.

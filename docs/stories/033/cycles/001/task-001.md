
# Tâche 001 — actions historiques

27 décembre 2026 à partir de 13 h 03, base 7fba426. Missions a1, r1, i1. Modèles et coût non relevés. Passage du serveur monolithique à legacy-actions. Périmètre src, legacy-actions, scripts Gradle racine, web/tests/e2e/ui.test.ts et inventaire.md. Extension avant lancement à infrastructure, ci/evidence.py, ci/test_build.py, nécessaire à la séparation et aux diagnostics. Conserver un seul module commun avec #032.

Voir [inventaire](../../inventaire.md) et build/033-*.log. Défaut initial de module absent, puis gradlew.bat verifyModules test --tests "*ActionResourceTest" quarkusBuild checkstyleMain checkstyleTest --max-workers=3, 49 succès, 142 sur ensemble Java, aucun ignoré. Trois tests CI, workflow.py --story 033, ESLint, Chromium avec axe et rejeu après redémarrage sur PostgreSQL 17 jetable, codes 0. Le schéma de test ajoutait des endpoints temporaires. Reprise de la comparaison immédiatement après gradlew.bat quarkusBuild --rerun-tasks -x installWeb --max-workers=3 puis python -B tools/verify_modules.py build/reference033 --self-test, code 0, build/033-contract-final.log. OpenAPI et neuf ressources identiques. Client identique hors CRLF.

NFR A/E par parcours clavier et axe, S et R par refus après révocation et comparaison de sept tables avant et après rejeu, Q par graphe et relecture favorable. Avertissements de packages partagés et scripts locaux à préserver. Prompt task-001-done.md.

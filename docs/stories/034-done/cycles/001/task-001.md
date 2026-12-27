
# Tâche 001 — dialogue local

27 décembre 2026 à partir de 12 h 49, base 7fba426. Missions a1 r1 b1 s1 i1. Modèles et coût non relevés. Avant, POST local-chat absent, build/red.xml. Après, le serveur contrôle acteur et lecture des projets dans SecurityGateway et transmet uniquement le message au modèle via REST Client. Panne signalée sans fournisseur de secours. Fichiers dans src, build.gradle.kts, compose.yaml, web/src dont client généré, web/tests et web/scripts.

gradlew.bat test --tests "*LocalChat*" donne 10 succès. Paquet, Checkstyle, npm.cmd --prefix web run check et lint, python -B tools/workflow.py --story 034, codes 0. Vitest ciblé 33 succès et Playwright avec axe, build/vitest.log et chat-ui.log. Reprise de la vérification des journaux même sur panne après six échecs. npm.cmd --prefix web test -- tests/probe-local-chat.test.mjs tests/runner-diagnostics.test.mjs donne 10 succès code 0, build/vitest-probe.log. Relecture favorable. Prompt task-001-done.md.

A/E, S et R vérifiés par parcours clavier, refus, erreurs, délais et reprise. Q par revue, compilation, typage et diagnostics. Voir suivi.md pour la recette CPU hors ligne, latence, mémoire et absence de marqueur. Périmètre de la fiche couvert après préchauffage, sans seuil de latence prescrit. L’appel à froid dépasse le délai et la sonde Compose Desktop reste à éprouver. Les références visuelles n’ont pas été remplacées.

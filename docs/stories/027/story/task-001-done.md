# Tâche #001 — Story #027 — Lier les rapports à leur construction

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Lire [story](../story.md), [conception](../conception.md), [qualité](../qualite.md) et [protocole](../non-fonctionnel.md). Appliquer C1 C4 C5 N1.
- Respecter AGENTS.md et CONTRIBUTING.md, JDK 25, anglais pour code, commentaires, tests et commits. Aucun commit ni publication.

## Objectif et tests
Fichiers autorisés : ci/evidence.py, ci/test_build.py, ci/test_broker.py et ci/README.md.

Émettre un manifeste v3 pour le protocole actuel 026. Lier chaque rapport, y compris interruption et échec, à la tentative, job, build, pipeline, SHA demandé et testé, versions et image. Mapper critère et commande de confiance par étape. Vérifier à la relecture, préserver les garanties Python de v2 et la compatibilité des archives v1/v2. Ne pas introduire de permission de promotion à cette étape. Tester échange entre builds et SHA même après recalcul du digest, champs absents, échec expurgé puis correction, récupération et lecture historique.

## Critère de fin — tests verts
Depuis la racine, exécuter `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` et `python -B tools/workflow.py`. Aucun test désactivé ni régression. Vérifier les seuils ciblés du protocole, documenter comportement observable et limites pour story-docs. Le coordinateur seul renomme après revue.

- Relecteur : story_relecture

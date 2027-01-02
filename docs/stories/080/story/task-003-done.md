# Tâche #003 - Story #080 - Garder toutes les réservations visibles après STOP

## Objectif

Corriger R104-01 de la [PR #104](https://github.com/bouquetf/iacockpit/pull/104).
Sur 0eb6150, une réservation existante placée après une règle prête reste dans
SQLite mais disparaît du statut publié pendant la remise et après arrêt.

- NFR: NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-Q-009
- [Story](../story.md), CA3 et CA4, [qualité](../qualite.md)
- Priorité P1
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : qa_regression

## Réalisation locale

Partir du dernier contrôle complet, y compris après un rafraîchissement Git.
Conserver les états des autres stories à chaque publication. Préserver les
contrôles avant remise, le format expurgé, les réservations et l’ordre de
traitement. Limiter le code à tools/resume_worker.py et tools/test_resume_worker.py.
Ni service réel, ni publication, ni activation.

## Vérification

Sur données synthétiques, établir une réservation puis vérifier la visibilité
des deux stories pendant une remise simulée et après STOP. Vérifier l’absence
de lancement injustifié, de fuite du jeton et de double traitement.
Reproduire avant la correction puis vérifier les tests ciblés. Depuis la racine
avec tools dans PYTHONPATH, exécuter
`python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow`
et `python -B tools/workflow.py --story 080`. Exiger zéro échec et une relecture
indépendante. Le coordinateur conserve les preuves du correctif séparément
du résultat de la PR publiée.

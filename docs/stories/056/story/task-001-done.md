# Tâche #001 — Story #056 — Comparer les diagnostics et appliquer la décision

## Objectif
Livrer en une modification cohérente la comparaison et son activation versionnée. Priorité P0.

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Lire la [story](../story.md), la [conception](../conception.md), la [qualité](../qualite.md) et les [exigences](../non-fonctionnel.md).

## Prompt
Implémenter C1 à C4 en Python standard, sur rapports normalisés locaux. Garder la validation stricte pour les plans antérieurs. Ne modifier aucun verdict passé. Prévoir une interruption explicite sans boucle sur preuve non comparable. Ne pas modifier le produit ni installer d’outil.

### Fichiers et contrats
- Créer tools/diagnostics.py et tools/test_diagnostics.py. CLI de comparaison JSON entre deux rapports, référence Git vérifiée, empreintes et classification par occurrence, statuts distincts succès, régression, attente. Éviter les messages bruts.
- Modifier .agents/skills/story-loop-fr/scripts/cycle.py et tests associés pour figer la politique dans les nouveaux plans.
- Aligner .agents/skills/validation-workflow-fr (grille, décision et fiches), validation-tasks-fr/SKILL.md, story-delivery-fr/SKILL.md et .codex/agents/qa_statique.toml. Documenter commande, format, collecte, activation et reprise dans docs/guides/workflow.md.

### Tests et critère de fin
Tester les scénarios de la story, les preuves invalides et la compatibilité des plans. Depuis la racine, exiger zéro échec sans désactiver de tests.
- `python -B tools/workflow.py`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Relecture indépendante et renommage par le coordinateur après validation uniquement.

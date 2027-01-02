# 001 - Vérifier localement la mise à jour IAFlow 0.10.0 (P1)

- Responsable : story_realisation
- Relecture : story_relecture
- Dépend de : aucune
- NFR: NFR-S-002 NFR-S-004 NFR-S-006 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009

## Périmètre

Vérifier ensemble le catalogue, les deux profils et le plan privé décrits dans la [story #077](../story.md). Appliquer la [matrice de validation](../non-fonctionnel.md) sans modifier les extensions locales ni les journaux de travail.

## Contrôles reproductibles

1. Comparer les composants installés au verrou et résoudre chaque capacité avec `iaflow plan CAPABILITY --json`.
2. Exécuter `python -B -m unittest discover -s tools -p test_workflow.py`, puis contrôler les profils sur copie isolée.
3. Lire le plan d’exemple dans un répertoire temporaire et comparer le résultat au JSON du guide.
4. Vérifier le rattachement des exigences avec `python -B tools/workflow.py --story 077`. Exécuter la suite applicable avec `python -B -m unittest discover -s tools` et conserver les résultats par révision.

La tâche couvre la vérification locale. La qualification du paquet et la décision de fusion restent ouvertes.

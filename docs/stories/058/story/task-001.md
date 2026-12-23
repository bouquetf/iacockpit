# Tâche #001 — Story #058 — Vérifier la préparation isolée de chaque worktree

## Objectif
Livrer C1 de la [story](../story.md) avec preuve reproductible.

## Contexte
- Dépend de : Aucune
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_regression
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Inventorier le profil versionné, le SDK et la JVM Gradle 25, les plugins requis et les dépendances web. Intégrer le diagnostic à la création et à la reprise sans écraser un changement local, importer une préférence privée ou installer globalement.

### Fichiers concernés
tools/workspace_check.py, tools/test_workspace_check.py et story-prepare-fr/SKILL.md. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Diagnostic local par prérequis, statut et remède. Distinguer configuration déclarée et disponibilité réelle.

### Tests à implémenter
Deux espaces jetables, profil local modifié, SDK absent puis rétabli. Répéter la préparation, comparer les empreintes des fichiers privés et des changements non suivis.

### Critère de fin — tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 058`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-001-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

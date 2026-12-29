# Tâche #003 — Story #058 — Inspecter le contenu réellement indexé avant commit

## Objectif
Livrer C3 et C4 de la [story](../story.md) avec preuve reproductible.

## Contexte
- NFR: NFR-R-003 NFR-C-006 NFR-C-007
- Constats : B03
- [Fiche B03](../validation/2026-12-27-1338-7fba426/B03.md) · C3 et C4. Réalisation suspendue jusqu’à validation de B02 et B01.
- Dépend de : Tâche #002 et Tâche #004
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_trace
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Fournir une commande de précommit locale avec activation explicite et réversible. Ne pas installer de hook partagé dans le dépôt actif. Matérialiser l’index dans un espace temporaire et comparer à HEAD. Revalider les empreintes avant décision. Maintenir la comparaison story avec la cible.

### Fichiers concernés
tools/inspect_index.py, tools/test_inspect_index.py, point d’entrée local de précommit et docs/guides/workflow.md. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Identifier index et HEAD, commande, versions, profil et contexte. Réutiliser uniquement une preuve complète et identique. Consommer le contrat commun avec #057 sans dépendance implicite à sa branche.

### Tests à implémenter
Tester index partiel avec correction uniquement sur disque, index changé durant le contrôle, preuve périmée et réemploi valide. Mesurer délai ajouté au commit. Vérifier indépendance CI et non-altération du worktree, de l’index et des hooks existants.

### Critère de fin - tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 058`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-003-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

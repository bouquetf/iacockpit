# Tâche #042 - Story #001 : Vérifier les diagnostics Python du workflow

## Objectif
Vérifier les diagnostics Python du workflow et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B09
- Fiche : [B09](../validation/2026-12-20-2006-0aba098/B09.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Vérifier le profil Python et caractériser les douze diagnostics avant modification. Préserver les méthodes de cycle de vie, les sorties contractuelles et les répertoires protégés sans mandat distinct. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| .agents/skills/story-loop-fr/scripts/cycle.py, tools/test_workflow.py et tests de changelog sous .agents/skills et ia/skills | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
assignment(body, number), inventory(story) et unittest.TestCase.setUp.

### Tests à implémenter
Vérifier l’acceptation d’une attribution valide, le refus du doublon et l’isolation des fixtures entre deux cas.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`
- `python -B -m unittest discover -s .agents/skills/story-docs/scripts`
- `python -B -m unittest discover -s ia/skills/story-docs/scripts`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

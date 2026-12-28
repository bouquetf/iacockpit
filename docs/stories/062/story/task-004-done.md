# Tâche #004 - Story #062 : Vérifier la reprise après interruption de la première référence

## Objectif
Commencer par caractériser. Si confirmé, publier la première référence intégralement, sans écrasement, et permettre une nouvelle collecte après interruption avant publication. Si infirmé, restituer la preuve sans modification.

## Contexte
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- NFR: NFR-R-001 NFR-R-004 NFR-R-005 NFR-Q-009
- [Story #062](../story.md) · C2, C4 · [Fiche B03](../validation/2026-12-27-2149-0178e43/B03.md)
- Constats : B03
- Dépend de : Aucune
- Alignement sur [la conception](../conception.md) et [les contrôles](../qualite.md). La tâche 001 demeure ouverte pour le parcours global.

## Prompt
Sur mandat explicite, contrôler la révision et appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Aucun commit ni publication. Intervenir uniquement sur le collecteur Python et son test, en série avec les autres tâches. Préserver le contrat, la séparation des projets et les données existantes.

La référence est écrite directement avec open('x') puis json.dump. Une interruption après création peut laisser un préfixe JSON que chaque reprise relira. Seul l’instantané courant est publié par remplacement. Risque déduit de la lecture, sans injection de panne durant cet audit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/tracking.py:288-315,325-334 | Vérifier puis corriger si confirmé | Vérifier la reprise après interruption de la première référence |
| tools/test_tracking.py | Compléter | Régression avec TrackingTest |

### Signatures / Structures
`publish(repo, output, project)`

### Tests à implémenter
Dans un répertoire temporaire synthétique, interrompre la première sérialisation après quelques octets puis relancer publish. Comparer les fichiers et l’identité de la référence à chaque étape.

Commencer par caractériser. Si confirmé, publier la première référence intégralement, sans écrasement, et permettre une nouvelle collecte après interruption avant publication. Si infirmé, restituer la preuve sans modification.

Changer le plan puis rejouer deux fois. Vérifier la référence initiale octet par octet. Ne jamais recréer silencieusement une référence manquante ou corrompue pour un instantané déjà publié.

### Critère de fin - tests verts
Depuis la racine, Python 3.13 et JDK 25, lancer `python -B tools/test_tracking.py -v` puis `python -B tools/workflow.py --story 062`. Exiger les deux sorties 0, aucune régression ni omission. Joindre preuve du cas avant et après.

Faire relire indépendamment. Seul le coordinateur renomme en task-004-done.md après validation, sans désactiver de test.

### Documentation
Consigner les résultats, limites et empreintes au reçu du cycle. Aligner si nécessaire la description en tête de tools/tracking.py. Réserver le guide et le journal à la livraison.

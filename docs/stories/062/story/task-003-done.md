# Tâche #003 - Story #062 : Reconnaître les clôtures groupées documentées

## Objectif
Établir la provenance par histoire et contenu, vérifier les trois intégrations et leurs liens de preuve sans attribuer le candidat de #056 aux autres. Contrôler les dénominateurs et blocages dépendants.

## Contexte
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_regression
- NFR: NFR-C-006 NFR-Q-009
- [Story #062](../story.md) · C1, C3, C5 · [Fiche B02](../validation/2026-12-27-2149-0178e43/B02.md)
- Constats : B02
- Dépend de : Aucune
- Alignement sur [la conception](../conception.md) et [les contrôles](../qualite.md). La tâche 001 demeure ouverte pour le parcours global.

## Prompt
Sur mandat explicite, contrôler la révision et appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Aucun commit ni publication. Intervenir uniquement sur le collecteur Python et son test, en série avec les autres tâches. Préserver le contrat, la séparation des projets et les données existantes.

Sans événement externe, collect_story renvoie integrated=False pour #001, #025 et #030 sur douze archives avec cycle. Le plan du dépôt les donne intégrées. La clôture b10e1de ne porte que Refs 056. Le filtre exige que chaque chemin ait le même numéro que le trailer. Les agrégats et dépendances en aval deviennent faux.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/tracking.py:120-163,180-206,235-262 | Vérifier puis corriger si confirmé | Reconnaître les clôtures groupées documentées |
| tools/test_tracking.py | Compléter | Régression avec TrackingTest |

### Signatures / Structures
`integration_history(repo), local_revisions(history, number, current)`

### Tests à implémenter
Lire git show --stat b10e1de et comparer le plan aux douze archives via integration_history puis collect_story. Simuler en test un historique à plusieurs déplacements et un seul trailer, candidats distincts et résultats conservés.

Établir la provenance par histoire et contenu, vérifier les trois intégrations et leurs liens de preuve sans attribuer le candidat de #056 aux autres. Contrôler les dénominateurs et blocages dépendants.

Un simple suffixe -done, une preuve altérée ou un historique incomplet ne suffisent jamais à confirmer la livraison. Conserver le cas individuel #032.

### Critère de fin - tests verts
Depuis la racine, Python 3.13 et JDK 25, lancer `python -B tools/test_tracking.py -v` puis `python -B tools/workflow.py --story 062`. Exiger les deux sorties 0, aucune régression ni omission. Joindre preuve du cas avant et après.

Faire relire indépendamment. Seul le coordinateur renomme en task-003-done.md après validation, sans désactiver de test.

### Documentation
Consigner les résultats, limites et empreintes au reçu du cycle. Aligner si nécessaire la description en tête de tools/tracking.py. Réserver le guide et le journal à la livraison.

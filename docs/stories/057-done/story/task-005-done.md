# Tâche #005 - Story #057 : Conserver le verdict si le cache facultatif est indisponible

## Objectif
Éviter une attente artificielle après une erreur de copie locale (C2 et C4).

## Contexte
- [Story 057](../story.md), [fiche B04](../validation/20261224-021250-b10e1de/B04.md), [audit](../validation/20261224-021250-b10e1de/index.md) sur b10e1de avec changements locaux.
- Constats : B04
- Dépend de : Tâche #004
- Nécessaire pour : Tâche #006
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_robustesse
- [Conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat explicite, sans commit, publication ni service partagé. Préserver les changements étrangers et les historiques.

Reproduire la panne sur le résultat de 004. Isoler la gestion des erreurs d’écriture de la seule copie facultative. Continuer à publier le rapport obligatoire et à calculer la transition sur le verdict établi. Conserver le blocage sur preuve absente, publication indispensable impossible ou état de reprise indisponible.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| `tools/validation_summary.py` | Modifier | Isolation des erreurs de sauvegarde |
| `tools/test_validation_summary.py` | Modifier | Couvrir la régression dans le même incrément |

### Signatures / Structures
Dans `compare(paths, snapshot, old, new, moves, full, counts)`, distinguer `EvidenceStore.save(self, request, proof, report)` de `validation_evidence.atomic_write(link, report)`. Conserver `summarize(target, pairs, *, full=False, waiting=None)`, `transition(key, proof, pending)` et le JSON v1.

### Tests à implémenter
Dans `SummaryTest`, partir d’une paire saine stable, cache vide, sorties et état accessibles. Injecter `PermissionError` uniquement sur `save`. Reproduire `pending=1` et `wait` avec jeton, puis exiger une classification, `pass`, `pending=0`, un lien lisible, aucun jeton ni attente artificielle et `promotion=False`. Rétablir le cache et notifier à rapports identiques, sans reprise indue. Vérifier le réemploi après sauvegarde réussie et le même verdict en mode complet. Tester séparément rapport absent et publication obligatoire impossible, sans succès. Sur attente réelle inchangée, zéro relance puis une seule reprise à réception, même après interruption.

### Critère de fin - tests verts
Depuis la racine, exiger un code 0 pour chaque commande sous Python 3.13.

- `python -B -m unittest discover -s tools -p test_validation_summary.py`
- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Aucune régression, aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-005-done.md après validation des critères et relecture indépendante.

### Documentation
Consigner dans le reçu la révision, les empreintes, versions, contrôles, commandes, codes, résultats et limites sans secret, chemin personnel ni rapport brut. Transmettre à story-docs le résultat technique et ses limites pour le guide workflow. Aucun changement fonctionnel ou HTTP.

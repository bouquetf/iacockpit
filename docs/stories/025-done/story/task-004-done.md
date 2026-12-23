# Tâche #004 - Story #025 : Vérifier l’arrêt du banc après une erreur Git précoce

## Objectif
Établir si le banc peut perdre une demande d’arrêt et garantir une sortie bornée en cas d’erreur.

## Contexte
- [Story #025](../story.md), C1 et C4, après la tâche #001 terminée sur la base 8661456 et son incrément local.
- [Fiche M01](../validation/20261222-1618-8661456/M01.md)
- Constats : M01
- Priorité : P2
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Alignement sur [la conception](../conception.md), [la qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Commencer par une caractérisation isolée avec garde de temps externe. Si le risque est infirmé, restituer uniquement le protocole et les preuves sans changement produit. Si confirmé, synchroniser initialisation et annulation, propager les erreurs du service et garantir la terminaison du pool même si le démarrage échoue. Préserver les arrêts CLI ordinaires et les nouveaux invariants de reprise.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, exemples de code, tests et messages de commit. Garder les explications fonctionnelles en français. Aucune exécution de code candidat, publication ou modification de l’audit. Aucun commit par l’auteur.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/measure.py, ci/queue_db.py, ci/service.py | Modifier si confirmé | Ajuster seulement si confirmé |
| ci/test_ci.py | Compléter si confirmé | Régression automatisée dans la même tâche |
| ci/README.md | Actualiser si confirmé | Procédure et limites |

### Signatures / Structures
measure() soumet serve(queue, True) puis appelle series(queue, number, service). Queue.exclusive() remet le signal à zéro, ce qui peut annuler Queue.stop() émis dans finally.

### Tests à implémenter
Après fixture(root), retenir le service par une barrière avant exclusive. Faire échouer le premier git de la série, libérer après stop dans la reproduction initiale. Utiliser un sous-processus surveillé et nettoyer même si la garde expire. Adapter la barrière au démarrage synchronisé pour vérifier une sortie non nulle avant la garde, aucun thread ni sonde résiduelle. Contrôler aussi les quatre séries nominales et le redémarrage.

### Critère de fin - tests verts (obligatoire)
Depuis la racine de confiance sous Windows avec Python 3.13, SQLite, Git, temporaires accessibles et Docker Linux local avec l’image figée de ci/README.md préchargée, exécuter dans l’ordre sur données synthétiques, cockpit arrêté.

1. `python -m compileall -q ci`
2. `python -m unittest discover -s ci -v`
3. `python -m ci measure`

Exiger trois codes 0, aucune régression ni test supprimé ou désactivé. CI-1 doit produire huit sondes passed en un échauffement et trois séries de deux branches, détection maximale < 60 s, pic de deux sondes et une au plus par branche, budget de 1 800 s par tentative vérifié aussi en accéléré. Aucune perte, aucun doublon automatique, lancement interdit ou secret exposé. Nettoyer les seules ressources du banc. Fournir versions, mesures, résultats expurgés et limites au relecteur indépendant. Seul le parent renomme en task-004-done.md après contrôles et revue favorables.

### Documentation
Consigner les conditions de sortie du banc et les limites de la reproduction dans le compte rendu. Transmettre à story-docs les effets et limites confirmés pour le guide et le journal après décision favorable.

### Interface locale
Sans objet pour cette CLI locale sans API HTTP.

# Tâche #009 - Story #025 — Signaler une relance annulée avant réservation

## Objectif
Rendre visible l’annulation de `retry` pendant la réconciliation. Garantir que le développeur peut distinguer cette interruption d’une relance admise et relancer explicitement le SHA initial.

## Contexte
- [Story #025](../story.md), C3 et C5, [fiche B04](../validation/20261222-2107-8661456/B04.md), base 8661456 et incrément Jenkins local.
- Constats : B04
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Tâche #007
- Nécessaire pour : Tâche #005
- Suivre la [conception](../conception.md), la [grille qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, diagnostics, tests et messages de commit en anglais. Reproduire B04 avant correction. Traiter le résultat absent dans la branche `retry` après réconciliation réussie. Émettre un diagnostic anglais explicite sur stderr et retourner un code non nul sans inventer d’identifiant. Conserver la garde transactionnelle et les droits des références. Aucun changement de protocole Jenkins.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/__main__.py | Modifier | Traiter l’annulation dans main() |
| ci/registry.py et ci/service.py | Consulter | Vérifier les retours du registre et du scan |
| ci/test_ci.py | Modifier | Couvrir la concurrence dans MonitorTest |
| ci/README.md | Modifier | Expliquer le diagnostic et la reprise |

### Signatures / Structures
`Registry.retry(parent)` appelle `admit(ref, sha, parent)`. Une génération périmée renvoie `None` avant insertion. Pour un couple `(identifier, status)`, conserver `report(attempt)`, y compris pour `stopped` après réservation. Préserver `report(None) == 0` pour les doublons automatiques de `scan(registry)`.

### Tests à implémenter
1. Créer un parent admis avec envoi simulé. Dans `main()`, déclencher et acquitter `stop` via un second registre pendant `Registry.reconcile()`, sans temporisation. Capturer stderr, stdout et le code. Exiger une annulation explicite, un code non nul, aucune annonce de succès, parent intact, une seule ligne et un seul envoi au total.
2. Vérifier qu’un scan du même SHA dans une nouvelle commande retourne 0 sans insertion ni POST supplémentaire. Après progression de branche, vérifier qu’un nouveau `retry` réussi ajoute exactement un enfant lié au parent et au SHA initial, avec un seul nouvel envoi.

### Critère de fin - tests verts
Depuis la racine sur clone de confiance, Python 3.13, Git et Docker Linux avec Compose, projet jetable unique. Conserver les preuves expurgées avant et après correction sous build/validation/.
1. `python -m unittest ci.test_ci.MonitorTest -v` avant et après, puis `python -m compileall -q ci`, `docker compose -f ci/compose.yaml config -q`, `python -m unittest discover -s ci -v` et `python -m ci measure`.
2. Après correction, codes 0, aucun test supprimé ou désactivé, huit succès, détection sous 60 s hors arrêt, une exécution au plus par branche et deux au total, plafond cumulé de 1 800 s vérifié en accéléré après interruption. Nettoyer uniquement les ressources du test.
3. Transmettre résultats et limites au relecteur. Le parent renomme en task-009-done.md seulement après validation et relecture indépendante.

### Documentation
Préciser en français dans ci/README.md la différence entre annulation sans enfant, réservation arrêtée et requête déjà envoyée. Transmettre à story-docs l’effet observable et les limites après GO. Aucun exemple HTTP requis pour cette CLI.

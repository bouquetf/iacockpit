# Tâche #003 - Story #025 : Limiter la durée cumulée d’une tentative

## Objectif
Conserver le début et l’échéance de la tentative sur disque pour empêcher tout renouvellement du délai au redémarrage.

## Contexte
- [Story #025](../story.md), C4, après la tâche #001 terminée sur la base 8661456 et son incrément local.
- [Fiche B02](../validation/20261222-1618-8661456/B02.md)
- Constats : B02
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_performance
- Dépend de : Tâche #002
- Alignement sur [la conception](../conception.md), [la qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Prolonger le schéma de #002 et la migration depuis la v1. Fixer l’échéance au premier démarrage, conserver started sur chaque reprise et recalculer le temps restant juste avant lancement sans arrondir à la hausse. À épuisement, signaler l’expiration sans nouveau lancement et conserver les garanties de nettoyage de #002. Traiter prudemment une origine ancienne indéterminée. Préserver la consultation dans status.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, exemples de code, tests et messages de commit. Garder les explications fonctionnelles en français. Aucune exécution de code candidat, publication ou modification de l’audit. Aucun commit par l’auteur.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/queue_db.py, ci/runner.py | Modifier | Persister puis appliquer le budget |
| ci/test_ci.py | Compléter | Régression automatisée dans la même tâche |
| ci/README.md | Actualiser | Procédure et limites |

### Signatures / Structures
Queue.claim() fournit à execute(config, row) les valeurs persistées. Borner docker(args, timeout) au reliquat de config.timeout_seconds fixé au départ. Queue.retry(parent) crée un identifiant lié avec son propre budget.

### Tests à implémenter
Piloter l’horloge sur base temporaire, y compris v1. Interrompre à 1 799 s sur 1 800, rouvrir plusieurs fois et vérifier au plus 1 s transmise, début inchangé dans Queue.history(). À 1 800 s et au-delà, aucun run. Vérifier une première exécution normale, l’expiration accélérée et une relance liée avec délai complet sans modifier le parent.

### Critère de fin - tests verts (obligatoire)
Depuis la racine de confiance sous Windows avec Python 3.13, SQLite, Git, temporaires accessibles et Docker Linux local avec l’image figée de ci/README.md préchargée, exécuter dans l’ordre sur données synthétiques, cockpit arrêté.

1. `python -m compileall -q ci`
2. `python -m unittest discover -s ci -v`
3. `python -m ci measure`

Exiger trois codes 0, aucune régression ni test supprimé ou désactivé. CI-1 doit produire huit sondes passed en un échauffement et trois séries de deux branches, détection maximale < 60 s, pic de deux sondes et une au plus par branche, budget de 1 800 s par tentative vérifié aussi en accéléré. Aucune perte, aucun doublon automatique, lancement interdit ou secret exposé. Nettoyer les seules ressources du banc. Fournir versions, mesures, résultats expurgés et limites au relecteur indépendant. Seul le parent renomme en task-003-done.md après contrôles et revue favorables.

### Documentation
Consigner le calcul de durée, la migration et la distinction entre reprise et relance dans le compte rendu. Transmettre à story-docs les effets et limites confirmés pour le guide et le journal après décision favorable.

### Interface locale
Sans objet pour cette CLI locale sans API HTTP.

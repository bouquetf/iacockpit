# Tâche #002 - Story #025 : Préserver les plafonds après interruption

## Objectif
Compter toute sonde survivante ou incertaine dans la capacité disponible jusqu’à confirmation de sa sortie.

## Contexte
- [Story #025](../story.md), C3 et C4, après la tâche #001 terminée sur la base 8661456 et son incrément local.
- [Fiche B01](../validation/20261222-1618-8661456/B01.md)
- Constats : B01
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Alignement sur [la conception](../conception.md), [la qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Le nom aléatoire disparaît au redémarrage. Enregistrer avant lancement une identité vérifiable propre à la file et à la tentative. Prévoir une migration transactionnelle de la v1 conservant historique, parent et début initial, y compris si une ancienne sonde reste impossible à identifier. Réconcilier sous verrou avant réattribution et réessayer les vérifications incertaines. Maintenir les réservations après échec de nettoyage. Ne jamais supprimer un conteneur sur son seul préfixe. Réautoriser avant reprise.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais code, commentaires, exemples de code, tests et messages de commit. Garder les explications fonctionnelles en français. Aucune exécution de code candidat, publication ou modification de l’audit. Aucun commit par l’auteur.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/queue_db.py, ci/service.py, ci/runner.py | Modifier | Réserver et réconcilier les sondes |
| ci/test_ci.py | Compléter | Régression automatisée dans la même tâche |
| ci/README.md | Actualiser | Procédure et limites |

### Signatures / Structures
Queue.exclusive(), Queue.claim() et Queue.finish(attempt, status) doivent partager la même définition de capacité occupée. Transmettre à execute(config, row) la ligne actualisée après réservation dans serve(queue, watch=False, runner=execute).

### Tests à implémenter
Sur SQLite temporaire et moteur simulé, interrompre run par SystemExit, rouvrir avec A vivante puis inconnue. Répéter avec expiration et échec de rm. Ajouter A2 et B, observer les sondes physiques, A2 attend et B peut occuper la seconde place. Vérifier qu’un conteneur tiers reste intact. Après sortie confirmée, reprendre sans perte ni doublon automatique et refuser une référence retirée.

### Critère de fin - tests verts (obligatoire)
Depuis la racine de confiance sous Windows avec Python 3.13, SQLite, Git, temporaires accessibles et Docker Linux local avec l’image figée de ci/README.md préchargée, exécuter dans l’ordre sur données synthétiques, cockpit arrêté.

1. `python -m compileall -q ci`
2. `python -m unittest discover -s ci -v`
3. `python -m ci measure`

Exiger trois codes 0, aucune régression ni test supprimé ou désactivé. CI-1 doit produire huit sondes passed en un échauffement et trois séries de deux branches, détection maximale < 60 s, pic de deux sondes et une au plus par branche, budget de 1 800 s par tentative vérifié aussi en accéléré. Aucune perte, aucun doublon automatique, lancement interdit ou secret exposé. Nettoyer les seules ressources du banc. Fournir versions, mesures, résultats expurgés et limites au relecteur indépendant. Seul le parent renomme en task-002-done.md après contrôles et revue favorables.

### Documentation
Consigner les états de nettoyage, le blocage prudent et la reprise après incident dans le compte rendu. Transmettre à story-docs les effets et limites confirmés pour le guide et le journal après décision favorable.

### Interface locale
Sans objet pour cette CLI locale sans API HTTP.

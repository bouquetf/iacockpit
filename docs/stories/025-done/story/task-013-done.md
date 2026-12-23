# Tâche #013 - Story #025 : Distinguer reprise et renouvellement du délai Jenkins

## Objectif
Établir sur la pile jetable qu’un redémarrage ne renouvelle pas le délai cumulé. La faiblesse de la preuve ne démontre aucun dépassement.

## Contexte
- [Story #025](../story.md), C4, base 8661456 et incrément local.
- [Fiche Q03](../validation/20261222-2321-8661456/Q03.md)
- Constats : Q03
- Priorité : P0
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Relire la [conception](../cycles/005/conception.md), la [qualité](../cycles/005/qualite.md), [CI-1](../cycles/005/non-fonctionnel.md) et la [spécification](../../../specification/ci-cd-locale.md). Réserver l’inspection globale finale à la tâche 005.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, exemples de code, tests et messages de commit en anglais. Aucun commit ni renommage par l’auteur. Préserver les travaux locaux et les tâches antérieures.

Rechercher d’abord une preuve brute complète sur les mêmes empreintes et images. Si elle exclut déjà un délai neuf, la soumettre au relecteur sans modification. Les durées historiques de jenkins009 et le nombre de succès du reçu 010 ne suffisent pas. Sinon caractériser le faux positif actuel (7 + 30 = 37 s admises), puis renforcer le test sans toucher au pipeline, aux seuils ou au produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/test_ci.py | Modifier si nécessaire | Renforcer uniquement la preuve d’expiration dans JenkinsTest |

### Signatures / Structures
Dans `JenkinsTest.test_controller_restart_keeps_one_timeout_budget`, garder `Cluster(timeout=30, hold=60)` et `cluster.compose("restart", "controller")`. Comparer la durée Jenkins en millisecondes avec les bornes existantes. Conserver `test_agent_loss_expiry_and_linked_retry` avec `Cluster(timeout=15, hold=45)`.

### Tests à implémenter
1. Après observation de Sleeping for, attendre 12 s avant le redémarrage. Mesurer l’intervalle réellement écoulé avec une horloge monotone et confirmer que la tentative est encore active à l’interruption. Exiger 30 000 ≤ duration < 39 000 ms. Un délai neuf implique au minimum 42 000 ms et doit échouer.
2. Après reprise, vérifier un seul départ pour l’identifiant, expiration explicite, résultat ABORTED dans Jenkins et le registre, aucune acceptation tardive ni double occupation.
3. Sur perte d’agent, exiger pour main et review 15 000 ≤ duration < 25 000 ms chacune, une seule pause, expiration ABORTED sans succès tardif. Vérifier la relance liée en attente puis son exécution sans chevauchement ni réutilisation de l’agent arrêté.
4. Archiver les trois durées brutes en ms avec états, identifiants synthétiques, chronologie et images. Contrôler les sorties disponibles avec des témoins synthétiques sans conserver de journaux sensibles. Signaler toute couverture partielle.

### Critère de fin - tests verts
Depuis la racine du worktree avec Python 3.13, Git, Docker Linux et Compose, utiliser exclusivement les projets jetables de la suite. Nettoyer uniquement leurs ressources. Conserver la reproduction initiale puis exiger le succès sur le même état final.

1. `docker compose -f ci/compose.yaml config -q`
2. `python -m compileall -q ci`
3. `python -m unittest ci.test_ci.JenkinsTest.test_controller_restart_keeps_one_timeout_budget -v`
4. `python -m unittest discover -s ci -v`

Exiger codes 0 sans saut, suppression, désactivation ou régression. Inspecter les fichiers concernés sur copie indexée identique avec PyCharm 2026.3.2, SDK 3.13 et profil Project Default de HEAD inchangé. Zéro erreur ou avertissement, même faible, sans masquage. Archiver sous build/validation/ les preuves expurgées et datées, versions, empreintes SHA-256, compteurs, sorties et limites. Une couverture non établie bloque la clôture.

Préserver les seuils CI-1 avant bascule sur pile jetable avec `python -B -m ci measure` après les modifications, preuves identiques réutilisables. Après échauffement, trois paires, détection sous 60 s hors arrêt, une exécution par branche et deux au total au maximum, budget cumulé de 1 800 s vérifié en accéléré. Aucun doublon, perte, accès interdit ou secret exposé.

Seul le parent peut renommer en task-013-done.md après contrôles verts et relecture indépendante.

### Documentation
Préciser que le budget de 1 800 s est vérifié par expiration accélérée, sans essai de trente minutes. Transmettre le résultat observable et les limites en français pour ci/README.md et story-docs. Aucune publication fonctionnelle avant GO.

### Exemples d’API
Aucun contrat HTTP créé ou modifié.

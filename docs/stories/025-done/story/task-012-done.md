# Tâche #012 - Story #025 : Conserver l’historique sur réponse de file invalide

## Objectif
Maintenir status et watch opérationnels sur réponse Jenkins mal formée puis rattacher le build sans nouvelle admission.

## Contexte
- [Story #025](../story.md), C3, base 8661456 et incrément local.
- [Fiche B06](../validation/20261222-2321-8661456/B06.md)
- Constats : B06
- Priorité : P0
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Relire la [conception](../cycles/005/conception.md), la [qualité](../cycles/005/qualite.md), [CI-1](../cycles/005/non-fonctionnel.md) et la [spécification](../../../specification/ci-cd-locale.md). Réserver l’inspection globale finale à la tâche 005.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, exemples de code, tests et messages de commit en anglais. Aucun commit ni renommage par l’auteur. Préserver les travaux locaux et les tâches antérieures.

Reproduire l’AttributeError au niveau de task.get dans lookup. Convertir les défauts de format des objets et collections nécessaires en ValueError maîtrisée à la frontière du client. Ne pas élargir les captures générales, ignorer une réponse invalide ou journaliser son contenu. Respecter les actions Jenkins sans paramètres et la priorité du build sur la file. Le cas imbriqué complète le contrôle de racine de la tâche 010 terminée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/client.py | Modifier | Valider les structures imbriquées consommées |
| ci/test_ci.py | Modifier | Ajouter la régression dans MonitorTest |

### Signatures / Structures
Conserver `Jenkins.query(self, path) -> dict`, `Jenkins.lookup(self, rows)` qui produit (row, status, url, result), `matches(item, expected)` et `parameters(row)`. Vérifier le traitement existant de ValueError dans `ci.service.reconcile(registry)` et la restitution de `ci.__main__.main()`.

### Tests à implémenter
1. Dans MonitorTest, admettre une pointe main sur registre jetable avec un unique POST simulé. Pour la tentative en attente, simuler Jenkins.request avec `{"items":[{"task":null}]}` puis `{"allBuilds":[]}`. Consommer le générateur via Registry.reconcile. Contrôler le refus de format, y compris racine non objet, action ou paramètre nul.
2. Rejouer via status avec configuration temporaire. Vérifier code 1, JSON local lisible sur stdout avec le même identifiant et état, diagnostic maîtrisé sur stderr sans jeton ni témoin synthétique placé dans la réponse.
3. Exécuter `watch(registry, cancelled)` avec arrêt borné après deux passages. Après la file invalide, rendre une file valide et un build de même job avec number, building, result et actions.parameters correspondant exactement à parameters(row). Vérifier lien et état réconciliés, aucune nouvelle tentative ni second POST. Un build d’une autre tentative ne doit pas correspondre.

### Critère de fin - tests verts
Depuis la racine du worktree avec Python 3.13, Git, Docker Linux et Compose, utiliser exclusivement les projets jetables de la suite. Nettoyer uniquement leurs ressources. Conserver la reproduction initiale puis exiger le succès sur le même état final.

1. `docker compose -f ci/compose.yaml config -q`
2. `python -m compileall -q ci`
3. `python -m unittest ci.test_ci.MonitorTest -v`
4. `python -m unittest discover -s ci -v`

Exiger codes 0 sans saut, suppression, désactivation ou régression. Inspecter les fichiers concernés sur copie indexée identique avec PyCharm 2026.3.2, SDK 3.13 et profil Project Default de HEAD inchangé. Zéro erreur ou avertissement, même faible, sans masquage. Archiver sous build/validation/ les preuves expurgées et datées, versions, empreintes SHA-256, compteurs, sorties et limites. Une couverture non établie bloque la clôture.

Préserver les seuils CI-1 avant bascule sur pile jetable avec `python -B -m ci measure` après les modifications, preuves identiques réutilisables. Après échauffement, trois paires, détection sous 60 s hors arrêt, une exécution par branche et deux au total au maximum, budget cumulé de 1 800 s vérifié en accéléré. Aucun doublon, perte, accès interdit ou secret exposé.

Seul le parent peut renommer en task-012-done.md après contrôles verts et relecture indépendante.

### Documentation
Décrire la lecture du dernier état connu pendant l’incident et la reprise sans renvoi automatique. Transmettre le résultat observable et les limites en français pour ci/README.md et story-docs. Aucune publication fonctionnelle avant GO.

### Exemples d’API
Aucun contrat HTTP créé ou modifié.

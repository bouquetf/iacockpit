# Tâche #009 - Story #057 : Vérifier les rapports restaurés pendant une attente mixte

## Objectif
Garantir que chaque lien restitué pendant une attente donne accès au rapport publié intact. Signaler toute perte sans masquer une régression ni consommer la reprise externe.

## Contexte
- [Story 057](../story.md), C4, [fiche B07](../validation/20261224-130035-b10e1de/B07.md), [audit](../validation/20261224-130035-b10e1de/index.md), b10e1de avec changements locaux, regressions-v1.
- Constats : B07
- Dépend de : Aucune
- Priorité : P2
- Responsable : fix_outillage
- Relecteur : qa_robustesse
- [Conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md). La tâche #007 couvre la panne de publication initiale. Ici la publication a réussi. La tâche #003 reste en attente de preuve externe.

## Prompt
Sur mandat de réalisation, lire AGENTS.md et CONTRIBUTING.md. Utiliser JDK 25 pour Gradle et les inspections. Écrire code, commentaires, tests, diagnostics et messages de commit en anglais. Préserver les historiques, le plan figé, les réglages IDE et les travaux tiers. Aucun commit, envoi ni appel à Jenkins partagé.

Dans restore_wait, après validation du jeton, du bilan et de la forme des chemins, lire les octets de chaque rapport sous ROOT. Comparer digest des octets à l’empreinte du nom de fichier. En cas de perte, erreur de lecture ou divergence, exclure tout lien défectueux et retourner une synthèse expurgée avec action review. Conserver les liens intacts, les régressions établies et le nombre réel de paires externes en attente. Terminer cette branche avant diagnostics.snapshot et transition. Ne pas réécrire le bilan ni déclencher de relance. Préserver les protections contre un jeton falsifié et le traitement des entrées nouvelles.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| tools/validation_summary.py | Modifier | Vérifier les rapports dans restore_wait et transmettre la décision à summarize |
| tools/test_validation_summary.py | Modifier | Étendre les scénarios d’attente mixte et de reprise |
| docs/guides/workflow.md | Adapter | Décrire la revue et la reprise après restauration |

### Signatures / Structures
Conserver `restore_wait(token, waiting, summary)`, `summarize(target, pairs, *, full=False, waiting=None)`, JSON v1, promotion fausse et codes CLI pass 0, regression 1, pending 2. Un bilan valide avec un lien perdu reste une attente traitée. Préserver le stockage SQLite et le mode --full.

### Tests à implémenter
1. Reprendre `test_mixed_wait_preserves_completed_results_without_git_or_classification` en répertoire temporaire. Avec une paire complète et une incomplète, vérifier deux notifications intactes avec le même jeton, action wait, zéro appel, zéro réemploi, aucun Git, classification, agent ou cycle. Lire les liens et vérifier leurs octets.
2. À entrées, jeton et bilan inchangés, supprimer le rapport publié, simuler PermissionError puis altérer ses octets dans des essais distincts. Couvrir pending et regression. Exiger review, zéro appel et réemploi, aucune promotion, aucun lien invalide, aucune fuite, une paire en attente et les régressions inchangées. Ajouter un second rapport valide et vérifier sa conservation.
3. Rétablir les octets d’origine, vérifier wait sans reprise puis fournir la preuve manquante. Observer une seule reprise puis already-processed entre processus. Comparer compteurs et verdicts au complet sur les mêmes entrées. Exiger zéro divergence de verdict, au moins un appel économisé sur rejeu valide et zéro reprise sans preuve nouvelle. Conserver les tests de panne de publication de #007.

### Critère de fin - tests verts
Depuis la racine sous Python 3.13.7, exiger le code 0 pour les contrôles suivants. Réutiliser uniquement les preuves complètes encore valides et rejouer les contrôles affectés ou incertains.

- `python -B -m unittest discover -s tools -p test_validation_summary.py`
- `python -B -m tools.validation_summary --help`
- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Renouveler la comparaison #056 selon le protocole de #006 sur candidat figé avec profil Git et répertoires IDE isolés par processus. Exiger zéro diagnostic new ou worsened et suspendre la décision si pending. Aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-009-done.md après validation et relecture indépendante.

### Documentation
Décrire dans le guide comment rétablir les rapports vérifiés puis notifier explicitement la réception. Consigner versions, empreintes, commandes, codes, durées, compteurs, verdicts et limites dans un reçu sans jeton, chemin privé ni rapport brut. Signaler les mesures indisponibles. Transmettre à story-docs après GO les conditions de consultation et la limite de la validation locale. Aucun contrat HTTP concerné.

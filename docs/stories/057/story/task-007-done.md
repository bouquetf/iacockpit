# Tâche #007 - Story #057 : Reprendre après réparation de la publication locale

## Objectif
Signaler la panne du rapport obligatoire sans bloquer la reprise sur des entrées identiques (C4).

## Contexte
- [Story 057](../story.md), [fiche B06](../validation/20261224-122129-b10e1de/B06.md), [audit](../validation/20261224-122129-b10e1de/index.md), b10e1de avec changements locaux, regressions-v1.
- Constats : B06
- Dépend de : Aucune
- Nécessaire pour : Tâche #008
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_robustesse
- [Conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md).

## Prompt
Sur mandat de réalisation, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour les inspections et Gradle. Code, commentaires, tests, diagnostics et messages de commit en anglais. Préserver les historiques, le plan figé, les changements tiers et les réglages IDE. Aucun commit, envoi ni Jenkins partagé.

Dans compare, distinguer l’échec de validation_evidence.atomic_write du rapport directement sous ROOT des entrées externes indisponibles. Dans summarize, traiter cette panne avant transition et save_wait, y compris en mode complet. Renvoyer review sans succès, promotion, lien fictif ni jeton externe réutilisable. Conserver les régressions déjà établies. Préserver la tolérance de la tâche #005 pour la copie facultative en cache.

Après réparation, la notification explicite consiste à invoquer de nouveau la CLI sur les mêmes paires sans --waiting pour la panne locale. Documenter aussi la reprise sans ancien jeton local bloqué. Ne programmer aucune relance. Conserver --waiting pour une véritable attente externe, sans consommer sa reprise lors d’une panne locale.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| tools/validation_summary.py | Modifier | Séparer erreur de sortie et attente |
| tools/test_validation_summary.py | Modifier | Étendre test_required_report_write_failure_blocks_success |
| docs/guides/workflow.md | Adapter | Décrire la notification et les limites |

### Signatures / Structures
Préserver `summarize(target, pairs, *, full=False, waiting=None)`, JSON v1 expurgé, promotion fausse et codes pass 0, regression 1, pending 2. Conserver la transaction SQLite de transition(key, proof, pending) et le contrôle de stabilité des entrées.

### Tests à implémenter
1. Injecter PermissionError uniquement à la publication obligatoire, wait/ et SQLite fonctionnels. Vérifier pending/review et absence de reprise automatique. Réparer puis notifier explicitement à contenu identique. Lire et vérifier chaque rapport lié, sur succès puis sur régression, avec verdict identique au complet.
2. Tester une attente mixte avec résultat disponible et paire manquante, puis panne locale à réception et réparation. Vérifier les liens et compteurs. Deux attentes externes identiques ne déclenchent aucune nouvelle classification, mission ou cycle. Après réception et publication réussie, une seule reprise même entre processus puis already-processed.
3. Conserver les scénarios de cache facultatif indisponible, preuve altérée et interruption. Mutualiser la comparaison IDE finale avec #008 et #006.
Exiger au moins un appel économisé sur rejeu identique valide, zéro divergence et aucune reprise sans preuve nouvelle.

### Critère de fin - tests verts
Depuis la racine sous Python 3.13.7, exiger le code 0. Réutiliser les preuves valides inchangées et exécuter uniquement les contrôles affectés ou incertains.

- `python -B -m unittest discover -s tools -p test_validation_summary.py`
- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Aucune régression, aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-007-done.md après validation et relecture indépendante.

### Documentation
Consigner versions, empreintes, commandes, codes, compteurs avant et après, limites et tokens indisponibles dans le reçu, sans secret, chemin personnel ni rapport brut. Transmettre à story-docs après GO les conditions de reprise et la nécessité d’une notification explicite. Aucun changement HTTP.

# Tâche #008 - Story #057 : Corriger les 53 diagnostics Python introduits

## Objectif
Ramener à zéro les diagnostics nouveaux ou aggravés sans perdre de couverture (C2 et C3).

## Contexte
- [Story 057](../story.md), [fiche B05](../validation/20261224-122129-b10e1de/B05.md), [audit](../validation/20261224-122129-b10e1de/index.md), b10e1de avec changements locaux, regressions-v1.
- Constats : B05
- Dépend de : Tâche #007
- Nécessaire pour : la revalidation de la tâche #006 avant la tâche #003
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- [Conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md).

## Prompt
Sur mandat de réalisation, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour les inspections et Gradle. Code, commentaires, tests, diagnostics et messages de commit en anglais. Préserver les historiques, le plan figé, les changements tiers et les réglages IDE. Aucun commit, envoi ni Jenkins partagé.

Partir des 53 identifiants du tableau B05, y compris les occurrences multiples (1 erreur, 42 avertissements, 10 faibles). Rapprocher chaque identifiant de la source après #007, sans se fier aux seuls numéros de ligne. Traiter ensemble les causes communes. Commencer par la référence non résolue de test_validation_summary.py à l’ancienne ligne 83 et les méthodes empruntées dynamiquement à DiagnosticTest. Rendre explicites les attributs de préparation et les types utilisés. Éviter la découverte en double des tests hérités. Corriger les imports, types et paramètres inutilisés sans neutraliser les inspections, élargir les exclusions ou modifier le généré.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| tools/test_validation_summary.py | Modifier | Préparation explicite de SummaryTest |
| tools/test_diagnostics.py | Consulter | Préserver le contrat des auxiliaires de 056 |
| tools/validation_metrics.py et tools/test_validation_metrics.py | Modifier | Paramètres et mesures |
| tools/validation_summary.py et tools/validation_evidence.py | Modifier | Imports et types |
| tools/test_validation_evidence.py | Vérifier | Contrats de stockage |

### Signatures / Structures
Préserver `summarize(target, pairs, *, full=False, waiting=None)`, JSON v1 expurgé, promotion fausse et codes pass 0, regression 1, pending 2. Maintenir full_check(control, source, run), Request, EvidenceStore et la lecture par FrozenReport. Vérifier les modes script et module.

### Tests à implémenter
Vérifier la découverte de chaque cas existant une fois, dont le refus de transition SQLite indisponible, la reprise de #007, l’expurgation et le refus de promotion. À SHA constant changer profil puis dépendance, tronquer une preuve, exiger le seul recalcul affecté. Maintenir les cas négatifs de 056 et la concordance avec le complet. Vérifier les trois paires synthétiques si la mesure change.
Exiger au moins un appel économisé sur rejeu identique valide, zéro divergence et aucune reprise sans preuve nouvelle.

### Critère de fin - tests verts
Depuis la racine sous Python 3.13.7, exiger le code 0. Réutiliser les preuves valides inchangées et exécuter uniquement les contrôles affectés ou incertains.

- `python -B -m tools.validation_summary --help`
- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Après stabilisation, partager avec #006 une seule comparaison isolée selon le [reçu 006](../cycles/002/task-006.md). PyCharm 2026.3.2, PythonCore et Pythonid 263.9005.85, profil Project Default versionné, JDK 25. Vérifier l’indexation et le même périmètre logique des deux exports privés complets, dont les six ajouts côté candidat. Exiger les mêmes empreintes avant et après collecte via `python -B tools/diagnostics.py --target b10e1de --snapshot`. Sur les exports hors dépôt, exiger le code 0 pour les trois commandes suivantes.

- `python -B tools/diagnostics.py --target b10e1de ../reference.json ../candidate.json`
- `python -B tools/validation_summary.py --target b10e1de --reports ../reference.json ../candidate.json`
- `python -B tools/validation_summary.py --target b10e1de --reports ../reference.json ../candidate.json --full`

Consigner new, worsened, unchanged, improved, resolved. Exiger zéro new et worsened, verdicts concordants et revue indépendante. Maintenir la pause si preuve incomplète ou instable. Le build de confiance unique relève de #003.

Aucune régression, aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-008-done.md après validation et relecture indépendante.

### Documentation
Consigner versions, empreintes, commandes, codes, compteurs avant et après, limites et tokens indisponibles dans le reçu, sans secret, chemin personnel ni rapport brut. Transmettre à story-docs après GO le bilan technique et l’absence de garantie de promotion locale. Aucun changement HTTP.

# Tâche #007 - Story #027 - Caractériser l’attente quand l’accusé suit le démarrage de l’agent

## Objectif
Déterminer si un accusé tardif peut faire rejeter un lot sain et masquer son occupation réelle. Distinguer une attente non mesurable d’un intervalle invalide.

## Contexte
- Constats : R03
- [R03](../validation/2026-12-25-2134-97325e7/R03.md) P1, risque à confirmer, [audit 005](../validation/2026-12-25-2134-97325e7/index.md), base 97325e7 et état local.
- Dépend de : Tâche #006
- Nécessaire pour : Tâche #004
- Responsable : fix_outillage
- Relecteur : qa_statique
- [Story](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md), C1 C2 N4.

## Prompt
Après mandat distinct, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour Gradle, compilation, tests et inspections. Code, commentaires, tests et commits en anglais. Aucun commit, envoi ni déploiement. Conserver le [plan 005](../cycles/005/plan.json) figé. Aucune attestation humaine préalable à la caractérisation.

Commencer par une mesure sur la fixture existante. Les [douze tentatives](../cycles/005/task-006.md) incluent deux démarrages Jenkins avant accusé, avec écarts agent positifs de 694 et 735 ms. Ne pas les assimiler au cas recherché ni rouvrir B08. Vérifier si l’ordre simulé est possible entre soumission, premier enregistrement ou rapprochement et entrée sur le nœud Jenkins. Si impossible, restituer l’invariant et les preuves sans changement produit. Si indécidable, garder la tâche ouverte. Uniquement si le risque est confirmé, limiter la correction à la mesure de file et aux tests de la sonde.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/registry.py, ci/jenkins/Jenkinsfile, ci/measure.py | Lire | Suivre submit, record et reconcile, les marqueurs et le calcul du pic |
| ci/qualification_metrics.py | Caractériser puis corriger si confirmé | Conserver les bornes vérifiées indépendamment de la disponibilité de la file |
| ci/test_broker.py | Utiliser QualificationBatchTests puis étendre si confirmé | Vérifier les bilans et le rejet des données invalides |

### Signatures / Structures
Comparer build_timing(registry, row, path, number, checks) et agent_interval(cluster, row, path, checks). Préserver le dictionnaire job, agent, start_ms, end_ms, la durée Jenkins ajoutée par interval et le contrôle peak(intervals) dans concurrency(cluster, broker, checks, target, source). Ne changer ni admission, ni authentification, ni verdict Jenkins, ni seuil.

### Tests à implémenter
1. Dans QualificationBatchTests.healthy(), isoler la ligne review créée par add_build(1). Avec horloge à 100 s et detected à 100,1 s, modifier uniquement admitted de 100,2 à 101,2 s. Garder les identités et les marqueurs Started à 101000 ms et Completed à 109000 ms. Observer run_batch(), les trois bilans et les intervalles transmis au calcul du pic avant toute correction.
2. Sur ce seul retard, exiger une attente indisponible motivée pour queueToAgentMs et queueMs, sans durée négative ni zéro inventé. Conserver les trois PASS, les bornes de review, le pic de deux, au plus une exécution par branche et le retour de la ligne source. Sur le témoin nominal, vérifier notamment 9800 ms et 9300 ms pour main/2.
3. Refuser séparément identité incohérente, marqueur absent, bornes inversées, chevauchement sur le même agent ou la même branche et dépassement des budgets. Préserver les trois bilans même sur erreur navigateur en premier ou dernier, sans fuite de marqueur ni succès global indu.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, Python 3.13, en série dans l’environnement jetable autorisé, exiger code 0 après caractérisation et résolution, sans régression ni test neutralisé.

- `python -B -m unittest ci.test_broker.QualificationBatchTests`
- `python -B -m unittest ci.test_broker ci.test_build`

Si la sonde change, demander au coordinateur seul de vérifier N4 avant revue finale avec `python -B -m ci.qualify_probe $revision --concurrency` sur deux copies froides synthétiques successives. Définir $revision au SHA complet vérifié contenant le changement. Jenkins et PostgreSQL jetables, Gradle 9.9.4, 4 CPU, 8 Gio et 10 Gio temporaires par runner, arrêt à saturation. Exiger code 0, trois demandes sur deux branches avec reprise, détection et admission sous 60 s hors arrêt, plafonds de concurrence précités et au plus 30 min cumulées par tentative. Relever collecte en ms, dispersion et nettoyage.

### Documentation
Restituer chronologie, versions, compteurs, sorties expurgées et conclusion motivée. Transmettre à story-docs les limites de lecture de la file dans ci/README.md. Seul le coordinateur renomme en task-007-done.md après tests verts et revue indépendante.

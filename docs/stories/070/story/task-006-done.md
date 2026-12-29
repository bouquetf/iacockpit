# Tâche #006 - Story #070 : Contrôler le droit d’attribution après attente d’un exécuteur

## Objectif

C2. Déterminer si Jenkins affecte un agent après retrait ou expiration du ticket en file et garantir le refus avant toute affectation.

## Contexte
- Constats : B09
- [Fiche B09](../validation/2026-12-28-2047-9a7b13e/B09.md) du [dossier](../validation/2026-12-28-2047-9a7b13e/index.md), base 9a7b13e6 avec modifications locales.
- Aligné sur `ClusterTests.test_synchronized_roles_and_lost_acknowledgement` et la décision d’admission de confiance.
- Nécessaire pour : Tâche #004
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1
- NFR: NFR-C-006 NFR-C-007
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt

Les deux cycles et la reprise de #004 sont consommés. Attendre un nouveau mandat avant toute modification ou exécution. Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Préserver les travaux existants. Aucun commit, publication, déploiement personnel ou renommage par l’auteur.

Commencer par un test de caractérisation. Le test existant retire le ticket pendant l’attente du verrou de branche. Isoler l’attente ultérieure d’un exécuteur. Aucune affectation indue n’est établie. Si la protection existe déjà, conserver le test et les preuves sans changement produit. Si le défaut est confirmé, corriger au minimum dans le contrôleur de confiance avant l’attribution et rejouer le test. Une observation incomplète laisse le risque ouvert.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/test_cluster.py` | Compléter | Coordonner les écritures avec #005 et conserver le test de verrou. |
| `ci/jenkins/init.groovy`, `ci/jenkins/Jenkinsfile` | Examiner et corriger seulement si confirmé | Contrôler le ticket à l’attribution sans désactiver le bac à sable. |
| `ci/broker.py` | Vérifier | Distinguer une requête reçue par le courtier d’une attribution Jenkins. |

### Signatures / Structures

Suivre `hostAdmission.approved()` via `BuildAuthorization.approved()`, `lock`, `node('metadata')`, puis `Request.active(self, registry)`. Les contrôles dans le nœud ou le courtier arrivent trop tard pour empêcher l’affectation. Conserver Jenkins seul ordonnanceur, le ticket hôte en lecture seule et sa propriété exclusive par build, y compris après redémarrage. Vérifier origine, paramètres, job, tentative et fraîcheur sans exposer de secret.

### Tests à implémenter

- NFR-C-006. Occuper les deux agents sur deux branches distinctes. Pour une troisième référence autorisée, constater la réservation puis la file d’attente d’exécuteur avec les deux agents toujours occupés. Corréler horodatages du contrôleur, tentative, référence, SHA, job, build, graphe et occupation effective des agents. Le seul marqueur `node` ne prouve aucune affectation.
- NFR-C-007. Retirer le ticket de test avant libération d’une place. Couvrir aussi la péremption selon la règle existante. Exiger refus avec motif expurgé consultable, zéro affectation, aucun `Started`, requête métier, paquet ou promotion. Vérifier les observations jusqu’à l’état terminal. Un simple dépassement de délai sans motif ne démontre pas le refus.
- Refaire avec ticket valide et attendre une seule attribution au bon build après libération. Préserver refus directs, reprise, un actif par branche et deux au total.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, suivre le [plan local](../../../guides/validation-locale.md) du futur candidat. Utiliser uniquement des données synthétiques et la pile jetable du dépôt. Réserver la qualification complète à #004 après revue indépendante et réservation valide.

Sous Docker Compose jetable avec images et plugins épinglés, ports dynamiques hors 8080, 15432 et 18080, lancer après autorisation du plan `python -B -m unittest ci.test_cluster.ClusterTests.test_synchronized_roles_and_lost_acknowledgement`. Inclure la caractérisation dans ce parcours ou lancer aussi `python -B -m unittest ci.test_cluster.ClusterTests` si elle est distincte. Joindre les deux chronologies et les inventaires avant et après nettoyage. Réutiliser les contrôles compatibles dans #004 selon le plan.

Exiger aussi `python -B tools/workflow.py --story 070`. Codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Appliquer `errors-v1` aux erreurs nouvelles ou aggravées, consigner séparément les avertissements. Joindre au reçu la révision, les commandes, les résultats positifs et négatifs par NFR et les limites. Livrer toute correction avec sa régression avant et après. Une preuve requise absente maintient la tâche ouverte. Seul le coordinateur renomme en `task-006-done.md` après validation et relecture indépendante.

### Documentation

Décrire le point de contrôle effectif, le motif de refus et les limites de la mesure. Transmettre les résultats et limites à `story-docs` après GO. Aucun nouveau contrat HTTP.

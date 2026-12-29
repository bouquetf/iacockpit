# Tâche #004 - Story #070 : Terminer la qualification concurrente des deux jobs

## Objectif

Réunir sur la révision finale les preuves de qualification des deux pipelines sur les paquets exacts, avec des intervalles complets pour le lot concurrent.

## Contexte
- Constats : B06
- [B06](../validation/2026-12-28-2047-9a7b13e/B06.md) du [dossier](../validation/2026-12-28-2047-9a7b13e/index.md), contrôle bloqué sur [B08](../validation/2026-12-28-2047-9a7b13e/B08.md), [B09](../validation/2026-12-28-2047-9a7b13e/B09.md) et [B10](../validation/2026-12-28-2047-9a7b13e/B10.md).
- Historique du [dossier précédent](../validation/2026-12-28-1628-9a7b13e/index.md) — [B06](../validation/2026-12-28-1628-9a7b13e/B06.md) reste ouvert. [B07](../validation/2026-12-28-1628-9a7b13e/B07.md) résolu selon l’audit, guides et exemples déjà vérifiés.
- Aligné sur `ClusterTests`, `BuildTests`, `ci/runner/browser.py` et `ci/qualification_metrics.py`.
- Dépend de : Tâche #003, Tâche #005, Tâche #006, Tâche #007
- Responsable : story_realisation
- Relecteur : qa_execution
- Priorité : P1
- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, déploiement personnel ou renommage de tâche. Préserver le travail des autres intervenants.

Les deux cycles et la [reprise de #004](../cycles/002/task-004.md) sont consommés. Aucun redémarrage ni engagement supplémentaire. Attendre un nouveau mandat et un plan réservé pour le futur candidat. La révision 19 a donné 26/26 et 6/6 sur deux suites distinctes. La mesure concurrente a échoué sur a0512622 à 47/48, sans marqueur de fin. Le pic observé de deux ne couvre pas tout le lot.

C1 à C6. Réutiliser les scénarios automatisés sur Jenkins jetable avec jeux synthétiques, les contrôles de construction complète et les mesures. Réutiliser uniquement les preuves inchangées compatibles avec le plan. Conserver les guides et exemples vérifiés. Laisser les diagnostics détaillés à #063 et la migration permanente à #071.

Périmètre initial limité pour ce périmètre — ci/test*.py, ci/measure.py, ci/qualification_metrics.py, ci/qualify_probe.py, ci/probe*.py, ci/README.md, docs/guides/workflow.md.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/test_cluster.py`, `ci/test_build.py`, `ci/test_qualification.py` | Vérifier | Contrôler les deux rôles et les cas négatifs sur la pile jetable. |
| `ci/measure.py`, `ci/qualification_metrics.py`, `ci/qualify_probe.py`, `ci/probe*.py` | Vérifier | Relier intervalles, contrôles et preuves au candidat exact. |
| `ci/jenkins/Jenkinsfile`, `ci/runner/browser.py` | Lire | Rapprocher marqueurs et profil du navigateur. |

### Signatures / Structures

Réutiliser `witness(repo, defect: str)`, `ClusterTests.test_synchronized_roles_and_lost_acknowledgement`, `BuildTests.test_targeted_builds_after_observer_restart`, `check_package(broker, row, source, target, receipt, elapsed, checks)` et `concurrency(cluster, broker, checks, target, source)`. Rapprocher par tentative et build le graphe, le journal, le registre, le manifeste et les empreintes des rapports et de `package.tar`. Le profil de `ci/runner/browser.py` fait foi.

### Tests à implémenter

- B06 · C1-C3 · NFR-C-002, 003, 006 et 007. Contrôle bloqué faute de preuves. Versionner le Jenkinsfile témoin dans les commits synthétiques des deux rôles. Après deux applications, seuls les deux jobs de confiance restent actifs et ignorent le témoin. Vérifier deux branches et master, événement répété après perte de réponse, redémarrage, relance liée, changement de cible seul et invalidation. Refuser avant allocation et sans mutation origine, branche, SHA ou routage inversé. Mesurer un chevauchement entre branches, un seul actif par branche et un pic global de deux.
- B06 · C4-C6 · NFR-C-006 à 008. Distinguer source et combinaison dans l’historique, les paramètres, le graphe et la console. Prouver admission, contrôles rapides, compilation, typage, lint, frontières de modules, Java avec PostgreSQL isolé, web, contrat OpenAPI en copie, construction, paquet, budgets applicables et vérification des preuves. Vérifier la promotion automatique du même paquet après approbation, santé et version en TEST isolé. Après intégration avec SHA distinct, vérifier le paquet propre de master par empreinte. Conflit, test rouge, sonde, omission, substitution, péremption ou panne de santé doivent empêcher la bascule et préserver la dernière TEST saine. Relire hors ligne motifs et archives sans secret témoin en succès et en échec.
- Sur le paquet exact sans reconstruction, vérifier les identités des 48 cas Playwright (3 accessibilité, 27 UI, 10 workflow, 8 release) et des 15 audits axe. Conserver rapports, résultats, traces disponibles et analyse des audits incomplets. Contrôler clavier, focus et alertes à 320 px, changement de projet avec brouillon, enregistrement et persistance, erreur et reprise sans double envoi. En cas d’intermittence, relever si possible élément actif et montage de l’alerte.
- Sur deux branches synthétiques puis une troisième demande, corréler réservation, démarrage, occupation et fin de chaque agent. Prouver que la troisième exécution attend une place. Exiger pour chaque paquet qualifié ses propres 48 réussites, 15 audits analysés et traces vérifiées. Ne jamais additionner des suites ou substituer un paquet. En échec, conserver le refus sans imposer de diagnostic supplémentaire pour la seule absence de `Completed`. Distinguer une approbation simulée d’un accord réel.
- NFR-C-010 et 011. Comparer les inventaires avant et après nettoyage, y compris en échec. Aucun accès croisé aux réseaux, volumes ou données, aucun processus, conteneur ou volume jetable résiduel.

Vérifier tous les scénarios automatisés de la fiche, étapes et intervalles, essais sur candidats valides et invalides, isolement, expurgation et nettoyage. Conserver les preuves réelles, les limites et les commandes de reproduction.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, sur données synthétiques, suivre le [plan local](../../../guides/validation-locale.md) du candidat après mandat et revue indépendante favorable. Utiliser uniquement la pile jetable du dépôt, Docker Compose, images et plugins épinglés, ports dynamiques hors 8080, 15432 et 18080. Aucune intervention sur Jenkins permanent ou sur les données personnelles. Le plan audité ne permet aucun démarrage final. Attendre `final_ready` et `action=start` pour la suite complète, le paquet et la qualification. En cas de `join`, rejoindre l’exécution commune. Utiliser Node et Chromium Playwright 1.66.1 verrouillés et axe 4.14.1.

Exécuter pour ce périmètre `python -B -m unittest ci.test_cluster ci.test_build`, `python -B -m unittest ci.test_qualification` et `python -B tools/workflow.py --story 070`. Joindre mesures, manifestes et journaux expurgés.

Inclure le parcours qualifiant dans les tests de bout en bout. Pour la mesure concurrente, utiliser `python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --concurrency` avec la variable fixée au SHA complet du candidat vérifié et les images approuvées. Cette mesure seule ne couvre pas master ni TEST.

Exiger les codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Joindre à chaque correction automatisable son test avant et après, dans le même changement. Appliquer `errors-v1`, consigner les avertissements séparément. Relier chaque constat et NFR à la révision, aux compteurs et aux preuves positives et négatives. Une preuve requise absente ou un échec maintient la tâche ouverte. Seul le coordinateur renomme en `task-004-done.md` après validation et relecture indépendante.

### Documentation

Notes historiques de B07 déjà satisfaites, conservées sans rouvrir les guides ni ajouter de contrôle. Les règles de migration, les recommandations et la restitution après GO restent applicables.

> B07 · C1-C6 · NFR-C-006 et 008. Rejouer les exemples des guides avec les deux rôles, une relance et un mauvais routage. Comparer les SHA, états, motifs et empreintes annoncés aux preuves observées.

B07. Remplacer les parcours actifs main/review par `iacockpit-branches` et `iacockpit-master`. Montrer déclenchement, relance, lecture des SHA source, cible, combiné et intégré selon le rôle, preuves, empreintes et absence de fusion automatique. Avant migration, suspendre les admissions, vider ou réconcilier la file, préserver ensemble base, configuration et archives. Expliquer le retour hors ligne et la récupération d’un verrou Git uniquement après vérification de son propriétaire et de son inactivité. Ne pas migrer l’instance permanente. Distinguer les recommandations de détection, durée, ressources et lecture à 80/120 colonnes des obligations. Transmettre les résultats observables et limites à `story-docs` pour la livraison après GO. Aucun nouveau contrat HTTP.

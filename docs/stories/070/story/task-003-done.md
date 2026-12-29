# Tâche #003 - Story #070 : Vérifier la promotion et le paquet du SHA intégré

## Objectif

Réserver la promotion aux pointes courantes prouvées et rendre le paquet du master intégré accessible par empreinte, sans perdre la dernière TEST saine.

## Contexte
- Constats : B03 B04 B05 M01
- Fiches P1 du [dossier](../validation/2026-12-28-1628-9a7b13e/index.md) — [B03](../validation/2026-12-28-1628-9a7b13e/B03.md), [B04](../validation/2026-12-28-1628-9a7b13e/B04.md), [B05](../validation/2026-12-28-1628-9a7b13e/B05.md), [M01](../validation/2026-12-28-1628-9a7b13e/M01.md)
- Aligné sur `Config.target_tip`, `promotion.inputs` et `deployment.process`.
- Nécessaire pour : Tâche #004
- Dépend de : Tâche #002
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1
- NFR: NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, déploiement personnel ou renommage de tâche. Préserver le travail des autres intervenants.

C3 à C6. Rapprocher le dépôt, les références source et cible, le job, les parents, le build et les empreintes jusqu’à TEST. Vérifier à nouveau les pointes lors de la décision, invalider une revue périmée. Préserver la lecture hors ligne des anciens rapports. Le build master doit rendre son propre paquet accessible par empreinte. Conserver les protections et l’automatisation de TEST de #028, sans toucher à l’installation personnelle.

Périmètre initial limité pour ce périmètre — ci/*.py pour preuves, courtier, vérification, TEST et leurs tests, ci/jenkins/Jenkinsfile si nécessaire à la cohérence du contrat.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/promotion.py`, `ci/evidence.py`, `ci/source.py`, `ci/registry.py` | Vérifier et corriger au besoin | Unifier le contrôle des pointes avec l’admission et préserver les archives. |
| `ci/service.py`, `ci/deployment.py` | Vérifier et corriger au besoin | Contrôler la bascule et caractériser la reprise de nettoyage. |
| `ci/broker.py`, `ci/jenkins/Jenkinsfile` | Vérifier et corriger si confirmé | Conserver le motif de #002 et distinguer les modes de qualification. |
| `ci/test_ci.py`, `ci/test_broker.py`, `ci/test_deployment.py`, `ci/test_deployment_runtime.py` | Modifier | Couvrir pointes, preuves, reprise et isolement avec dépôts synthétiques et runtime simulé. |

### Signatures / Structures

Aligner `tips(config, row)` dans `inputs(registry, row)` et `decision(registry, row, approved)` sur `Config.target_tip(self, ref=None)` avec la vraie référence. Conserver le couple vide pour master, la cible exacte pour la PR et les contrôles de `terminal(registry, row, manifest, digest)`. Réutiliser la synchronisation de confiance sans soumettre de build supplémentaire. Séparer la vérification hors ligne des manifestes du droit de promotion. Suivre `scan(registry, runtime=None)`, `process(registry, runtime: Runtime)` et `cleanup(registry, runtime, candidate)`.

### Tests à implémenter

- B03 · C5-C6 · NFR-C-006 et 007. Sur la fixture de `ci.test_sync.SyncTest`, simuler la soumission et admettre deux branches et master. Vérifier les trois lignes courantes, leur rejet immédiat après avancée de master sans scan puis les six lignes après scan, soit douze décisions. Après squash ou rebase, exiger un master sans cible, son propre SHA, ses parents et son archive vérifiée. Refuser l’ancien SHA et le paquet de branche.
- B04 · C3 et C5 · NFR-C-006 et 007. Suspendre le polling, déplacer seulement la cible publiée puis rendre l’origine indisponible. Vérifier la fraîcheur à la décision et à la bascule. Refuser toute pointe périmée ou invérifiable, invalider l’accord, préserver la lecture hors ligne et la TEST active. Accepter le couple courant après observation fiable et nouvelle validation complète.
- B05 · C4-C5 · NFR-C-006 à 008. Caractériser d’abord le mode qualifiant avec navigateur, y compris PASS terminal et REUSED. Accepter le reçu exact lié au manifeste final, refuser son absence ou sa substitution et vérifier le diagnostic Jenkins expurgé hors ligne. La construction historique sans `--browser` et la sonde restent visiblement non qualifiantes et non promouvables. Aucun contournement aval établi.
- M01 · C2 et C5 · NFR-C-010 et 011. Caractériser d’abord deux scans en panne Git avec ACTIVE, RETIRED et une promotion en file, puis rétablir Git. Tracer les appels du runtime, le registre SQLite et les ressources. Aucun démarrage indu, ACTIVE préservée, une seule suppression autorisée de RETIRED et récupération sans résidu.
- Pour chacun des deux risques B05 et M01, si infirmé, restituer les preuves sans changement produit. Sinon corriger au minimum et rejouer le test.
- NFR-C-010 et 011. Comparer les inventaires avant et après nettoyage, y compris en échec. Aucun accès croisé aux réseaux, volumes ou données, aucun processus, conteneur ou volume jetable résiduel.

Cible seule modifiée, conflit, preuve omise ou substituée, test rouge, sonde, révision intégrée distincte et conservation de la dernière TEST saine. Tester l’accès vérifié au paquet master.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, sur données synthétiques, suivre le [plan local](../../../guides/validation-locale.md) du candidat après mandat et revue indépendante favorable. Utiliser uniquement la pile jetable du dépôt, Docker Compose, images et plugins épinglés, ports dynamiques hors 8080, 15432 et 18080. Aucune intervention sur Jenkins permanent ou sur les données personnelles.

Exécuter pour ce périmètre `python -B -m unittest ci.test_ci ci.test_broker ci.test_deployment ci.test_deployment_runtime` et `python -B tools/workflow.py --story 070`.

Exiger les codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Joindre à chaque correction automatisable son test avant et après, dans le même changement. Appliquer `errors-v1`, consigner les avertissements séparément. Relier chaque constat et NFR à la révision, aux compteurs et aux preuves positives et négatives. Une preuve requise absente ou un échec maintient la tâche ouverte. Seul le coordinateur renomme en `task-003-done.md` après validation et relecture indépendante.

### Documentation

Transmettre à #004 la distinction entre construction et qualification, le refus des pointes périmées, la récupération TEST et la vérification du paquet intégré. Transmettre les résultats observables et limites à `story-docs` pour la livraison après GO. Aucun nouveau contrat HTTP.

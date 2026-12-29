# Tâche #002 - Story #070 : Router les admissions et les étapes dans deux pipelines

## Objectif

Prouver que chaque tentative autorisée utilise le bon job, respecte la réservation de branche et rend la cause réelle de son arrêt lisible dans Jenkins.

## Contexte
- Constats : B01 B02
- Fiches P1 du [dossier](../validation/2026-12-28-1628-9a7b13e/index.md) — [B01](../validation/2026-12-28-1628-9a7b13e/B01.md), [B02](../validation/2026-12-28-1628-9a7b13e/B02.md)
- Aligné sur `Registry.observe`, `hostAdmission.approved()` et `JenkinsTest.expired_interval`.
- Nécessaire pour : Tâche #003
- Dépend de : Tâche #001
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Priorité : P1
- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, déploiement personnel ou renommage de tâche. Préserver le travail des autres intervenants.

C1 à C4. Intégrer la synchronisation au scan. Liste explicite des branches, cible master sans autociblage, registre durable, réponse perdue, relance liée et réconciliation. Exactement deux jobs actifs nommés selon la fiche. Implémenter les décisions de conception sur l’autorisation hôte contrôlée avant node même en appel direct, la réservation par branche et les étapes visibles. Épingler les plugins utiles et désactiver les anciens jobs. Mettre à jour les consommateurs des noms et identités, conserver la lecture historique et les garanties de TEST. Réserver la décision de promotion et les tests de bout en bout aux tâches suivantes.

Périmètre initial limité pour ce périmètre — ci/jenkins/, ci/compose.yaml, ci/example.json, ci/*.py pour admission, configuration, client, exécution et adaptation des fixtures et tests de routage.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/test_ci.py`, `ci/jenkins/Jenkinsfile` | Modifier | Mesurer les intervalles au contrôleur et rendre le motif en console. |
| `ci/broker.py`, `ci/test_broker.py` | Modifier | Transporter et tester un motif expurgé sans ambiguïté avec le reçu. |
| `ci/test_cluster.py`, `ci/test_sync.py` | Vérifier | Rejouer admission, concurrence et redémarrage. |
| `ci/jenkins/`, `ci/compose.yaml`, `ci/example.json`, `ci/*.py` | Vérifier | Préserver le routage existant et ses consommateurs dans le périmètre ci-dessus. |

### Signatures / Structures

Conserver `Registry.admit(self, ref, sha, parent=None)` et le rapprochement de `Jenkins.submit(self, row)` par tentative. Vérifier `hostAdmission.approved()` avant `node` et après réservation. Pour B02 adapter ensemble `Mailbox.reply(self, request: Request, status, duration, digest=None)` et sa lecture dans le Jenkinsfile. Conserver identité, statut, durée et empreinte optionnelle. Distinguer le motif par une liste fermée, sans relayer de texte candidat ni confondre un diagnostic avec une empreinte.

### Tests à implémenter

- B01 · C3 · NFR-C-002 et 003. Reproduire `JenkinsTest.test_agent_loss_expiry_and_linked_retry`. Les 14 684 ms calculées avec la fin du build ne prouvent pas une expiration anticipée. Dans `expired_interval`, comparer réservation et sortie effective horodatées sur la même horloge du contrôleur par tentative, même sur interruption. Corriger le délai réel seulement si confirmé. Exiger pour la relance 15 000 ≤ durée < 25 000 ms, conserver les autres bornes, rejeter une interruption prématurée injectée. Rapprocher les trois ABORTED du registre et de Jenkins. Mesurer un pic de deux, aucun chevauchement sur une même branche.
- B02 · C4 · NFR-C-008. Comparer succès, conflit et indisponibilité du runner. Distinguer les deux arrêts par un motif textuel cohérent avec le courtier, sans étape ultérieure. Vérifier le refus d'une réponse incohérente et la relecture hors ligne sans secret témoin après nettoyage.
- C1 à C3 · NFR-C-006 et 007. Réappliquer deux fois, vérifier uniquement `iacockpit-branches` pour A et B et `iacockpit-master` pour master sans cible. Refuser origine, référence, SHA et rôle erronés même en appel direct, sans allocation ni mutation du registre de confiance. Vérifier relance avec parent, dédoublonnage après perte de réponse et redémarrage, sans nouveau POST incertain.
- NFR-C-010 et 011. Comparer les inventaires avant et après nettoyage, y compris en échec. Aucun accès croisé aux réseaux, volumes ou données, aucun processus, conteneur ou volume jetable résiduel.

Démontrer réapplication, rôles inversés, SHA inconnu, déduplication et reprise, branches concurrentes et sérialisation par branche. Tests unitaires et cluster de métadonnées jetable sur ports dynamiques. Adapter les scénarios existants sans affaiblir les assertions.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, sur données synthétiques, suivre le [plan local](../../../guides/validation-locale.md) du candidat après mandat et revue indépendante favorable. La reprise de #002 du cycle 001 est consommée. Attendre un nouveau mandat hors de cette reprise. Utiliser uniquement la pile jetable du dépôt, Docker Compose, images et plugins épinglés, ports dynamiques hors 8080, 15432 et 18080. Aucune intervention sur Jenkins permanent ou sur les données personnelles.

Exécuter pour ce périmètre `python -B -m unittest ci.test_sync ci.test_ci ci.test_cluster` et `python -B tools/workflow.py --story 070`.

Vérifier également le protocole du courtier avec `python -B -m unittest ci.test_broker`.

Exiger les codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Joindre à chaque correction automatisable son test avant et après, dans le même changement. Appliquer `errors-v1`, consigner les avertissements séparément. Relier chaque constat et NFR à la révision, aux compteurs et aux preuves positives et négatives. Une preuve requise absente ou un échec maintient la tâche ouverte. Seul le coordinateur renomme en `task-002-done.md` après validation et relecture indépendante.

### Documentation

Transmettre le routage, la lecture des intervalles et des motifs ainsi que les limites de réconciliation pour les guides de #004. Transmettre les résultats observables et limites à `story-docs` pour la livraison après GO. Aucun nouveau contrat HTTP.

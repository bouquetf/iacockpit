# Tâche #005 - Story #070 : Revalider une paire source et cible redevenue courante

## Objectif

C3 et C5. Déclencher une nouvelle tentative au retour d’une paire déjà observée, sans dupliquer les notifications consécutives ni réactiver un ancien accord.

## Contexte
- Constats : B08
- [Fiche B08](../validation/2026-12-28-2047-9a7b13e/B08.md) du [dossier](../validation/2026-12-28-2047-9a7b13e/index.md), base 9a7b13e6 avec modifications locales.
- Aligné sur `Registry.observe` et la sonde v72b du [reçu](../validation/2026-12-28-2047-9a7b13e/revues.md).
- Nécessaire pour : Tâche #004
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Priorité : P1
- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt

Les deux cycles et la reprise de #004 sont consommés. Attendre un nouveau mandat avant toute modification ou exécution. Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Préserver les travaux existants. Aucun commit, publication, déploiement personnel ou renommage par l’auteur.

Reproduire d’abord le défaut sur le registre réel. L’index unique historique `automatic` et la clause `ON CONFLICT` empêchent la réadmission. Adapter ensemble la migration et la réservation transactionnelle pour dédupliquer l’observation courante par dépôt, branche et routage. Garder les tentatives, les archives et les liens de parenté. Ne jamais rejouer à l’aveugle un envoi incertain.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/registry.py` | Modifier | Assurer l’unicité concurrente et la reprise sur SQLite. |
| `ci/deployment.py`, `ci/promotion.py` | Vérifier et adapter si nécessaire | Refuser l’ancien accord à la décision et à la bascule. |
| `ci/test_ci.py`, `ci/test_sync.py`, `ci/test_deployment.py` | Compléter | Couvrir retour des pointes, reprise, migration et refus. |
| `ci/test_cluster.py` | Compléter au besoin | Coordonner avec #006 les écritures successives et le contrôle des intervalles. |

### Signatures / Structures

Conserver `Registry.admit(self, ref, sha, parent=None)`, `_reserve(self, ref, sha, parent, tips)`, `retry(self, parent)` et le retour identifiant et état ou `None`. Rapprocher `current_attempt(db, ref)`, `latest(registry, db, candidate)` et `decision(registry, row, approved)`. Préserver le refus des pointes non publiées et la cible vide de master.

### Tests à implémenter

- NFR-C-006 et 007. Sous SQLite isolé, simuler uniquement Git et le transport. À source fixe, observer les cibles A, B, B, A. Compter les soumissions cumulées pour cette branche. Reproduire 1, 2, 2, 2 puis exiger 1, 2, 2, 3. Le dernier A devient courant avec un identifiant neuf, sans parent. Refuser les preuves et accords du premier A et de B pour cette tentative. Préserver la dernière TEST saine. Accepter les nouvelles preuves complètes avec accord propre.
- Inverser les rôles source et cible sur Git synthétique. Redémarrer l’observateur, y compris après perte de réponse, et répéter la pointe sans soumission supplémentaire. Vérifier la lisibilité de l’historique migré et une relance manuelle avec parent explicite.
- NFR-C-002 et 003. Soumettre simultanément plusieurs notifications du retour à A et exiger une seule nouvelle admission automatique. Distinguer les compteurs d’admission des intervalles Jenkins vérifiés en #004, au plus un actif par branche et deux au total.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, suivre le [plan local](../../../guides/validation-locale.md) du futur candidat. Utiliser uniquement des données synthétiques et la pile jetable du dépôt. Réserver la qualification complète à #004 après revue indépendante et réservation valide.

Lancer `python -B -m unittest ci.test_ci.MonitorTest ci.test_sync` et `python -B -m unittest ci.test_deployment.DeploymentTests`. Joindre compteurs, identifiants, filiations et décisions. Rapprocher les intervalles réels de la suite réservée de #004.

Exiger aussi `python -B tools/workflow.py --story 070`. Codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Appliquer `errors-v1` aux erreurs nouvelles ou aggravées, consigner séparément les avertissements. Joindre au reçu la révision, les commandes, les résultats positifs et négatifs par NFR et les limites. Livrer toute correction avec sa régression avant et après. Une preuve requise absente maintient la tâche ouverte. Seul le coordinateur renomme en `task-005-done.md` après validation et relecture indépendante.

### Documentation

Décrire la différence entre répétition, retour d’une pointe et relance liée, ainsi que l’invalidation de l’accord. Transmettre les résultats et limites à `story-docs` après GO. Aucun nouveau contrat HTTP.

# Tâche #008 - Story #070 : Documenter la migration du registre jetable vers v7

## Objectif

Permettre à l’opérateur de reconnaître la version attendue après réouverture et de distinguer historique, nouvelle admission et relance dans le guide CI.

## Contexte

- Constats : M02
- [Fiche M02](../validation/2026-12-29-0221-9a7b13e/M02.md) et [index](../validation/2026-12-29-0221-9a7b13e/index.md), base 9a7b13e avec modifications locales.
- Priorité : P3, facultative pour le verdict local.
- Responsable : story_realisation
- Relecteur : qa_regression
- Dépend de : Aucune
- NFR: NFR-C-006 NFR-C-008
- [Story #070](../story.md), C2 et C3, [conception](../conception.md) et [qualité](../qualite.md). Les tâches #004 et #005 sont terminées. M02 concerne la version annoncée depuis #005.

## Prompt

Si la correction est retenue, appliquer AGENTS.md et CONTRIBUTING.md. Garder les explications en français, le code, les exemples de code, commentaires, tests et messages de commit en anglais. Utiliser JDK 25 pour Gradle, compilation, tests Java et inspections.

Dans « Reprise hors ligne », conserver la suspension des admissions, le drainage, la réconciliation des tentatives incertaines, la sauvegarde cohérente et le retour hors ligne. Maintenir le contrôle préalable des archives v4. En cas de refus, laisser les services arrêtés et préserver les preuves sans forcer la migration.

Renvoyer aux prérequis de démarrage. Vérifier le dossier privé voisin `.authorizations` avant redémarrage, le préparer seulement s’il manque et préserver tout dossier existant. Ne pas présenter l’échec supposé en son absence comme reproduit.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `ci/README.md` | Modifier | Corriger la procédure sur pile jetable et illustrer la reprise. |

### Signatures / Structures

- Lire `Registry(config)` dans `ci/registry.py`. À installation inchangée, les registres v4, v5 et v6 passent à `PRAGMA user_version=7`. Un registre v7 reste en v7.
- Vérifier le montage en lecture seule avec `create_host_path: false` dans `ci/compose.yaml` et les règles de `ci/source.py`. Garder les anciennes archives consultables hors ligne sans réactiver une cible obsolète. Avec origine synchronisée, une nouvelle admission de branche vise `refs/heads/master`. Le job master reste sans cible.

### Tests à implémenter

Réutiliser le test synthétique ci-dessous sans changer les tests. Pour NFR-C-006, comparer l’exemple à `Registry.admit` à source fixe et cibles A, B, B, A. Après réouverture depuis v6, l’historique est intact. Le second B ne déclenche rien. Huit observations concurrentes du retour à A donnent une seule tentative neuve, soit 1, 2, 2, 3 soumissions cumulées. Distinguer ce retour sans parent, qui exige un nouvel accord, d’une relance liée à sa tentative parente.

Pour NFR-C-008, relire la procédure pour vérifier que les archives et diagnostics restent consultables hors ligne, sans secret ni écrasement. Contrôler par lecture les règles d’accord et de relance et les versions autres que v6, hors preuve du test ciblé.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine avec Python 3.13 et Git, obtenir le code 0 pour chaque commande.
   - `python -B -m unittest ci.test_ci.MonitorTest.test_returning_target_after_v6_migration_is_reserved_once`
   - `python -B tools/workflow.py --story 070`
   - `git diff --check -- ci/README.md`
2. Consigner version, résultats et limites par NFR. Faire vérifier les deux critères de M02 par qa_regression. Aucune régression, aucun test supprimé ou désactivé.
3. Renommer en `task-008-done.md` uniquement après validation complète.

### Documentation

Transmettre à `story-docs` après GO la version attendue, les prérequis et les limites de la vérification synthétique. Aucune migration réelle, modification de schéma ou d’admission. L’instance permanente relève de #071.

Aucun contrat HTTP concerné.

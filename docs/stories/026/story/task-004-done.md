# Tâche #004 - Story #026 : Identifier le module et ses consommateurs

## Objectif

Rendre le diagnostic de compilation fiable quand le symbole change ou que la bibliothèque échoue elle-même.

## Contexte

- [Story 026](../story.md), C6 et CI-2. Base bf0c614 avec incrément local des tâches #001 et #002 terminées.
- [Fiche B01](../validation/20261223-0332-bf0c614/B01.md)
- Constats : B01
- Priorité : P1
- Responsable : fix_outillage
- Relecture : qa_regression
- Dépend de : Aucune
- Lire la [conception](../conception.md), la [stratégie](../qualite.md) et le [protocole](../non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit, déploiement ou changement de pile permanente.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Corriger la classification des tâches Gradle. |
| ci/test_broker.py, ci/test_build.py | Modifier | Étendre EvidenceTests.test_diagnostics et BuildTests.test_defects. |

### Signatures / Structures

Conserver le couple motif et détails de inspect_log(stage: str, code: int, output: bytes). Croiser la tâche FAILED et le graphe contrôlé par verifyModules dans build.gradle.kts (racine dépendante de :foundation). Distinguer le module en erreur, le consommateur observé et les consommateurs potentiels. Si la cause reste ambiguë, expliciter cette limite. Éviter la décision fondée sur le seul texte ActorProvider et toute publication de symboles ou de journaux bruts.

### Tests à implémenter

Soumettre à inspect_log('quick', 1, output) deux journaux UTF-8. Pour > Task :compileJava FAILED avec rupture de Actor.id(), identifier la racine consommatrice et la dépendance concernée. Pour > Task :foundation:compileJava FAILED avec ActorProvider.java, identifier foundation en échec et la racine seulement potentielle. Préserver le témoin consumer initial et une erreur locale sans rupture. Dans witness(repo, defect), associer chaque cas à son SHA, vérifier le motif archivé, quick FAIL et aucun paquet. Rejouer le nominal PASS et vérifier l’expurgation.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, le cluster Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser exclusivement des données synthétiques. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0 et témoins négatifs refusés pour le motif attendu. Aucune régression, aucun test supprimé ou désactivé pour contourner un contrôle. Vérifier les six étapes nominales du wrapper et du client jusqu’au paquet, zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default y compris faible. Détection en moins de 60 s hors arrêt, une tentative par branche et deux au total au maximum, 30 min cumulées par tentative. Arrêter en cas de saturation. Aucun contrôle manquant ne vaut succès.

Joindre SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Seul le parent renomme en task-004-done.md après tests verts, critères validés et revue indépendante de qa_regression.

### Documentation

Transmettre à story-docs en français la lecture du diagnostic et les limites d’attribution des consommateurs. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

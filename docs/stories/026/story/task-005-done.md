# Tâche #005 - Story #026 : Contrôler les rapports JUnit de tous les modules

## Objectif

Mesurer le risque de faux succès des sous-modules puis corriger la collecte uniquement si le risque est confirmé.

## Contexte

- [Story 026](../story.md), C4, C6 et CI-2. Base bf0c614 avec incrément local des tâches #001 et #002 terminées.
- [Fiche B02](../validation/20261223-0332-bf0c614/B02.md)
- Constats : B02
- Priorité : P1
- Responsable : fix_outillage
- Relecture : qa_couverture
- Dépend de : Aucune
- Lire la [conception](../conception.md), la [stratégie](../qualite.md) et le [protocole](../non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit, déploiement ou changement de pile permanente.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/isolation.py, ci/runner/verify.gradle | Modifier | Si confirmé, aligner la collecte et les contrôles Gradle. |
| ci/test_build.py | Modifier | Ajouter les révisions de caractérisation dans un dépôt jetable. |

### Signatures / Structures

Commencer par comparer les rapports produits et les compteurs archivés. Si le risque est infirmé, restituer les preuves sans changement produit. Sinon, aligner java_reports(runner, guard) et Sandbox.run sur les tâches Test obligatoires déterminées dans verifyRunnerStage pour les projets Java avec sources de test. Vérifier les rapports attendus même si leur répertoire manque. Conserver les limites de lecture, le refus des liens, Flyway racine et les champs agrégés junit lus par check_report(folder, stage). Ajouter les totaux par module sans exposer de XML brut.

### Tests à implémenter

Dans foundation synthétique, comparer un test vert seul, un vert et un désactivé, puis une exécution dont le rapport attendu est retiré. Vérifier les sommes exactes racine et module sur le nominal. Exiger un blocage avec motif dès le contrôle Java pour chaque anomalie, sans packaging. Vérifier le succès sans sources de test dans foundation, puis le refus des erreurs, échecs et liens. Utiliser une image approuvée intégrant la version vérifiée du script si celui-ci change.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, le cluster Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser exclusivement des données synthétiques. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_build.BuildTests.test_defects ci.test_build.BuildTests.test_isolated_builds
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0 et témoins négatifs refusés pour le motif attendu. Aucune régression, aucun test supprimé ou désactivé pour contourner un contrôle. Vérifier les six étapes nominales du wrapper et du client jusqu’au paquet, zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default y compris faible. Détection en moins de 60 s hors arrêt, une tentative par branche et deux au total au maximum, 30 min cumulées par tentative. Arrêter en cas de saturation. Aucun contrôle manquant ne vaut succès.

Joindre SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Seul le parent renomme en task-005-done.md après tests verts, critères validés et revue indépendante de qa_couverture.

### Documentation

Transmettre à story-docs en français les compteurs par module, les exemptions sans sources et le résultat de la caractérisation. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

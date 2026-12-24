# Tâche #007 - Story #026 : Démontrer le blocage Jenkins sur contrôle ignoré

## Objectif

Prouver sur Jenkins le refus d’un contrôle obligatoire ignoré et la consultation du diagnostic après nettoyage.

## Contexte

- [Story 026](../story.md), C4 et CI-2. Base bf0c614 avec incrément local des tâches #001 et #002 terminées.
- [Fiche B05](../validation/20261223-0332-bf0c614/B05.md)
- Constats : B05
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Lire la [conception](../conception.md), la [stratégie](../qualite.md) et le [protocole](../non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit, déploiement ou changement de pile permanente.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/test_build.py | Modifier | Ajouter un témoin à witness et des assertions dans BuildTests.test_defects. |
| ci/runner/probe.py, ci/test_broker.py | Consulter | Lire uniquement les témoins skipped et de sortie vide. |

### Signatures / Structures

Reprendre dans witness(repo, defect) le cas skipped de probe(witness) en construisant uniquement une révision synthétique. Inclure gateway avec une source Java et la configuration de foundation puis ignorer checkstyleMain via onlyIf dans ce module. Vérifier que la garde verifyRunnerStage cible bien :gateway:checkstyleMain. Conserver le cas missing de dépendance hors ligne et le test unitaire de sortie vide. Ne modifier aucune règle de confiance.

### Tests à implémenter

Suivre par SHA et tentative la demande jusqu’à FAILURE. Après assert_clean(self, owner), relire hors ligne verify_manifest(folder, row) et summary(folder, row, width) à 80 et 120 colonnes. Exiger quick FAIL, motif missing required check distinct de missing offline dependency et durée mesurée. Vérifier les étapes suivantes BLOCKED sans rapport ni exécution, zéro composant, paquet ou ressource orpheline. Rejouer le nominal sans saut et vérifier PASS. Si le contrôle échoue, transmettre l’écart sans élargir le mandat aux corrections produit.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, le cluster Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser exclusivement des données synthétiques. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_build.BuildTests.test_defects ci.test_build.BuildTests.test_isolated_builds
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0 et témoins négatifs refusés pour le motif attendu. Aucune régression, aucun test supprimé ou désactivé pour contourner un contrôle. Vérifier les six étapes nominales du wrapper et du client jusqu’au paquet, zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default y compris faible. Détection en moins de 60 s hors arrêt, une tentative par branche et deux au total au maximum, 30 min cumulées par tentative. Arrêter en cas de saturation. Aucun contrôle manquant ne vaut succès.

Joindre SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Seul le parent renomme en task-007-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français le motif du contrôle ignoré et la consultation hors ligne. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

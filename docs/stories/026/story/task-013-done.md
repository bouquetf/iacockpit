# Tâche #013 - Story #026 : Garantir la relecture des diagnostics publiés

## Objectif

Refuser tout succès contradictoire avant réponse pour que la reprise des deux agents reste possible. Le défaut de contenu est distinct de la borne de taille traitée par la tâche 008.

## Contexte

- [Story 026](../story.md), C3, C4 et CI-2. Base bf0c614 avec incrément local du cycle 003.
- [Fiche B10](../validation/20261223-2019-bf0c614/B10.md)
- Constats : B10
- Priorité : P0
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/003/conception.md), la [stratégie](../cycles/003/qualite.md) et le [protocole](../cycles/003/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Conserver les valeurs échangées et régénérer les sources générées depuis leurs entrées. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Partager la règle de cohérence entre décision et relecture. |
| ci/broker.py | Modifier | Garantir le verdict avant archivage et réponse. |
| ci/test_broker.py | Modifier | Contrôler le cycle écriture, lecture et reprise. |
| ci/test_build.py | Modifier | Vérifier l’arrêt et la tentative suivante sur Jenkins. |

### Signatures / Structures

Aligner inspect_log(stage: str, code: int, output: bytes), Lane.handle(request, stop) et check_report(folder, stage). Pour PASS et verified, exiger notamment exitCode nul, failed vide et notices.react nul. Conserver les autres gardes par étape. Produire un refus motivé dès la détection et appeler Evidence.record(name, status, duration, reason, details, *, package=None) avant la réponse. Garder les rapports expurgés limités à 64 Kio et les contrôles d’intégrité à la lecture.

### Tests à implémenter

Reprendre build/v303-report.log avec AdmissionTests.admitted_build(folder), un dossier temporaire et une doublure de ci.broker.cleanup. Soumettre à inspect_log("quick", 0, output) les cinq lignes suivantes, seules puis avec séparément not wrapped in act et > Task :test FAILED.

```text
> Task :verifyRunnerStage
BUILD SUCCESSFUL in 1s
> Task :verifyModules
> tsc --noEmit
> eslint . --max-warnings 0
```

Exiger PASS sur le témoin seul et échec motivé sans dépendance exécutée ni paquet pour chaque contradiction. Vérifier la réponse, summary(folder, row, width) et deux Broker.recover() successifs sur disque, avec motifs et durées inchangés. Altérer séparément le rapport puis un diagnostic de succès même avec empreinte recalculée et exiger le rejet. Sur Jenkins jetable injecter les marqueurs sur copies synthétiques et faire réussir une nouvelle tentative saine après refus.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-013-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français la consultation des refus après reprise et les limites en cas d’archive altérée. Attendre le GO confirmé, éventuellement avec réserves facultatives, pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

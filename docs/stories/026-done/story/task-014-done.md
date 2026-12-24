# Tâche #014 - Story #026 : Aligner la longueur du nom de job avant admission

## Objectif

Refuser une configuration incompatible avant soumission pour éviter une attente sans rapport. Le rejet du message a été observé, le délai reste à caractériser.

## Contexte

- [Story 026](../story.md), C1, C4 et CI-2. Base bf0c614 avec incrément local du cycle 003.
- [Fiche B11](../validation/20261223-2019-bf0c614/B11.md)
- Constats : B11
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_regression
- Dépend de : Aucune
- Suivre la [conception](../cycles/003/conception.md), la [stratégie](../cycles/003/qualite.md) et le [protocole](../cycles/003/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Conserver les valeurs échangées et régénérer les sources générées depuis leurs entrées. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/source.py | Modifier | Valider chaque nom configuré. |
| ci/jenkins/init.groovy | Modifier | Contrôler la configuration avant création. |
| ci/broker.py | Consulter | Consulter la limite du protocole et la conserver. |
| ci/test_ci.py | Modifier | Couvrir lecture, registre et migration. |
| ci/test_broker.py | Modifier | Exercer la frontière du message. |
| ci/test_cluster.py | Modifier | Contrôler les jobs Jenkins et les deux modes. |
| ci/README.md | Modifier | Documenter la limite et la migration. |

### Signatures / Structures

Conserver la grammaire [a-zA-Z0-9_-]{1,64} de Request.parse(agent, message) pour Config.job(ref) dans Config.read(path, *, offline=False) et pour les noms de jobs au démarrage Groovy. Vérifier l’ensemble avant tout effet sur les jobs ou le registre. Signaler explicitement les noms non pris en charge sans les tronquer. Préserver les règles sur les alias, références et tentatives.

### Tests à implémenter

Comparer 64 puis 65 lettres j dans une copie isolée de JOBS. Construire le message en séparant par des espaces 026, agent1, le nom, 42, 32 lettres a, quick et 1798050000. Exiger acceptation puis Invalid request pour Request.parse("agent1", message). Utiliser l’heure courante en intégration. Ajouter nom vide, caractère interdit, longueur 1 et les trois jobs livrés. Vérifier Config.read avec et sans offline et les modes build et metadata sur registre v4, puis redémarrage et migration selon ci/README.md. Vérifier la prise en charge des noms admis dans leur mode et la réponse du courtier en build. Pour chaque rejet, prouver une erreur immédiate avant soumission, aucune attente Jenkins, aucune création partielle et un registre inchangé.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests ci.test_ci.MonitorTest ci.test_cluster.ClusterTests
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-014-done.md après tests verts, critères validés et revue indépendante de qa_regression.

### Documentation

Transmettre à story-docs en français les noms autorisés et la marche à suivre pour migrer un nom incompatible sans perdre les tentatives. Attendre le GO confirmé, éventuellement avec réserves facultatives, pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

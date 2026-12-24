# Tâche #003 - Story #026 : Finaliser le paquet après la dernière garde

## Objectif

Garantir la reprise des deux agents après une interruption tardive de la collecte.

## Contexte

- [Story 026](../story.md), C4, C5 et CI-2. Base bf0c614 avec incrément local des tâches #001 et #002 terminées.
- [Fiche B03](../validation/20261223-0332-bf0c614/B03.md)
- Constats : B03
- Priorité : P0
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Lire la [conception](../conception.md), la [stratégie](../qualite.md) et le [protocole](../non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit, déploiement ou changement de pile permanente.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/isolation.py, ci/broker.py, ci/evidence.py | Modifier | Différer la publication et réconcilier la tentative interrompue. |
| ci/test_broker.py, ci/test_build.py | Modifier | Étendre AdmissionTests et BuildTests.test_lost_agent. |

### Signatures / Structures

Sandbox.run(self, stage: str, guard) écrit actuellement package.tar et renseigne components avant le dernier guard() de Lane.handle(self, request: Request, stop). Préparer les octets vérifiés séparément. Publier le composant avec Evidence.record(self, name, status, duration, reason, details) seulement après cette garde et en cas de succès. Traiter aussi l’interruption entre écriture du paquet et sauvegarde du manifeste. Nettoyer les seuls fichiers transitoires ou paquets non validés de la tentative concernée. Conserver la validation stricte de verify_manifest(folder, row).

### Tests à implémenter

Reproduire Unexpected components après cinq PASS et package BLOCKED. Injecter séparément une perte d’agent à la dernière garde sur la pile Jenkins et une interruption avant publication. Appeler deux fois Broker.recover() et vérifier le même état BLOCKED lisible, motif et durée disponibles, zéro composant, paquet restant ou ressource orpheline. Vérifier la disponibilité des deux agents, le refus des archives altérées et une nouvelle tentative PASS avec un seul paquet lié au SHA et une empreinte recalculée.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, le cluster Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser exclusivement des données synthétiques. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_lost_agent
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0 et témoins négatifs refusés pour le motif attendu. Aucune régression, aucun test supprimé ou désactivé pour contourner un contrôle. Vérifier les six étapes nominales du wrapper et du client jusqu’au paquet, zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default y compris faible. Détection en moins de 60 s hors arrêt, une tentative par branche et deux au total au maximum, 30 min cumulées par tentative. Arrêter en cas de saturation. Aucun contrôle manquant ne vaut succès.

Joindre SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Seul le parent renomme en task-003-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français le diagnostic après interruption et la relance par tentative distincte. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

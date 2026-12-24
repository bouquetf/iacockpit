# Tâche #006 - Story #026 : Prouver la séparation des tentatives et des rapports

## Objectif

Compléter les preuves de séparation sans présumer une fuite.

## Contexte

- [Story 026](../story.md), C1, C5 et CI-1. Base bf0c614 avec incrément local des tâches #001 et #002 terminées.
- [Fiche B04](../validation/20261223-0332-bf0c614/B04.md)
- Constats : B04
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_securite
- Dépend de : Aucune
- Lire la [conception](../conception.md), la [stratégie](../qualite.md) et le [protocole](../non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit, déploiement ou changement de pile permanente.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/test_build.py | Modifier | Compléter BuildTests.test_isolated_builds et inspect_sandboxes. |
| ci/test_broker.py | Modifier | Vérifier le détecteur sur des rapports synthétiques. |

### Signatures / Structures

Conserver les contrôles de inspect_sandboxes(self, owner) et assert_clean(self, owner). Pendant deux copies froides simultanées du même SHA, déposer un marqueur synthétique privé distinct dans chaque espace temporaire hors sources. Vérifier sa présence locale et son absence dans l’autre tentative. Examiner tous les rapports, manifestes et consoles avant destruction sans afficher les valeurs, même en cas d’assertion échouée. Ne modifier ni le produit ni les droits des runners.

### Tests à implémenter

Commencer par un rapport synthétique contaminé détecté et un rapport propre accepté. Sur la pile dédiée, exiger zéro divulgation, aucun accès croisé, aucune clé, socket, route vers le contrôleur ou cache partagé inscriptible. Contrôler les quotas de 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner et relever les pics avec cadence et limites de mesure. Comparer inventaires et verdicts PASS après déplacement de branche, recalculer les empreintes des paquets et vérifier le nettoyage. Signaler toute mesure indisponible.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, le cluster Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser exclusivement des données synthétiques. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_isolated_builds
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0 et témoins négatifs refusés pour le motif attendu. Aucune régression, aucun test supprimé ou désactivé pour contourner un contrôle. Vérifier les six étapes nominales du wrapper et du client jusqu’au paquet, zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default y compris faible. Détection en moins de 60 s hors arrêt, une tentative par branche et deux au total au maximum, 30 min cumulées par tentative. Arrêter en cas de saturation. Aucun contrôle manquant ne vaut succès.

Joindre SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Seul le parent renomme en task-006-done.md après tests verts, critères validés et revue indépendante de qa_securite.

### Documentation

Transmettre à story-docs en français la portée des preuves d’isolation et les limites des mesures de ressources. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

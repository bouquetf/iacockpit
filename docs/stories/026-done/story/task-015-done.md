# Tâche #015 - Story #026 : Expliquer l’interruption après expiration de la session

## Objectif

Afficher le motif d’interruption confirmé dès la première consultation après expiration sans redémarrage du courtier. Préserver la séparation des réponses acquise avec la tâche 010.

## Contexte

- [Story 026](../story.md), C4 et CI-2. Base bf0c614 avec incrément local du cycle 003.
- [Fiche B12](../validation/20261223-2019-bf0c614/B12.md)
- Constats : B12
- Priorité : P2
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/003/conception.md), la [stratégie](../cycles/003/qualite.md) et le [protocole](../cycles/003/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Conserver les valeurs échangées et régénérer les sources générées depuis leurs entrées. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/broker.py | Modifier | Réconcilier la session expirée et garantir le nettoyage. |
| ci/evidence.py | Modifier | Réutiliser la finalisation idempotente. |
| ci/test_broker.py | Modifier | Simuler échéance et états incertains. |
| ci/test_build.py | Modifier | Comparer les deux délais sur le même agent. |

### Signatures / Structures

Dans Lane.serve(stop), à l’expiration au-delà de 60 s, reprendre les garanties de Lane.finish_previous() avant recover_evidence(folder, row). Recouper registre terminé, résultat ABORTED ou FAILURE, URL, dépôt, agent, job, référence, SHA, numéro et paramètres Jenkins. Remplacer waiting for prerequisite par interrupted, retry required uniquement après confirmation. Préserver le nettoyage même sur erreur, pending_cleanup et le blocage en cas de doute. Ne promouvoir aucun paquet ni rejouer une étape.

### Tests à implémenter

Simuler l’horloge et comparer 60 s et 61 s. Couvrir Jenkins actif, indisponible, paramètres discordants et nettoyage défaillant. Exiger zéro fin présumée, aucune réallocation dangereuse et aucune réponse au mauvais demandeur. Rejouer BuildTests.test_cancelled_between_stages avant expiration puis attendre 61 s après ABORTED confirmé dans une variante distincte (build/v303-expiry2.log). Lire manifeste et summary(folder, row, width) avant admission du successeur sur le même agent, après son succès et après chacun de deux Broker.recover(). Dès expiration confirmée, exiger ABORTED côté Jenkins, quick PASS et durée conservée, étapes restantes BLOCKED avec interruption explicite stable et aucun paquet du premier essai. Chronométrer le successeur depuis sa propre admission et exiger six PASS sans confusion de SHA ni de réponses.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_cancelled_between_stages
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-015-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français le motif après annulation confirmée et les limites de visibilité quand Jenkins est indisponible. Attendre le GO confirmé, éventuellement avec réserves facultatives, pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

# Tâche #008 - Story #026 : Borner les rapports avant publication

## Objectif

Garantir la relecture des rapports publiés sans bloquer la reprise des deux agents.

## Contexte

- [Story 026](../story.md), C4 et CI-2. Base bf0c614 avec incrément local du cycle 002.
- [Fiche B06](../validation/20261223-0844-bf0c614/B06.md)
- Constats : B06
- Priorité : P0
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/002/conception.md), la [stratégie](../cycles/002/qualite.md) et le [protocole](../cycles/002/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Normaliser les faits et borner la sérialisation atomique. |
| ci/broker.py | Consulter | Vérifier les contraintes de l’appel et les garanties existantes. |
| ci/test_broker.py | Modifier | Ajouter la caractérisation déterministe et les cas limites. |
| ci/test_build.py | Modifier | Vérifier le parcours Jenkins sur révisions synthétiques. |

### Signatures / Structures

Dans inspect_log(stage: str, code: int, output: bytes), reconstruire les compteurs sans recopier les espaces variables. Vérifier dans write_json(path, value) la taille exacte des octets définitifs, indentation et saut de ligne compris, avant toute publication par record_stage(folder, stage, status, duration, reason, details). Partager la limite de 64 Kio avec read_json(path, expected=None). En cas de dépassement résiduel, enregistrer un refus borné et cohérent avec la réponse de l’agent. Préserver les empreintes, le manifeste v1 et le refus des archives altérées.

### Tests à implémenter

Reproduire en mémoire la sortie web avec plus de 70 000 espaces entre Tests et le compte. Comparer au compte normal, sans sortie brute. Tester 65 535, 65 536 et 65 537 octets sérialisés. Les deux premiers JSON valides doivent rester lisibles, le dernier doit être refusé avant écriture sans fichier partiel ni PASS. Vérifier sur dossier jetable la chaîne complète jusqu’à deux Broker.recover() successifs, puis une nouvelle tentative valide. Altérer une archive témoin et vérifier le refus. Confirmer sur Jenkins le diagnostic relisible après nettoyage et le nominal intact.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-008-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français la limite en octets, le motif de refus et les conditions de reprise. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

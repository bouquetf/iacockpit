# Tâche #011 - Story #026 : Identifier les modules supplémentaires en erreur

## Objectif

Cibler un échec de compilation dans un module supplémentaire admis par verifyModules.

## Contexte

- [Story 026](../story.md), C6 et CI-2. Base bf0c614 avec incrément local du cycle 002.
- [Fiche B01](../validation/20261223-0844-bf0c614/B01.md)
- Constats : B01
- Priorité : P1
- Responsable : fix_outillage
- Relecture : qa_regression
- Dépend de : Aucune
- Récurrence après la [tâche #004](task-004-done.md) sur le module supplémentaire gateway. Les témoins Actor déjà traités restent verts.
- Suivre la [conception](../cycles/002/conception.md), la [stratégie](../cycles/002/qualite.md) et le [protocole](../cycles/002/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Étendre le diagnostic sans archiver de nom libre. |
| ci/isolation.py et build.gradle.kts | Consulter | Vérifier les contraintes de l’appel et les garanties existantes. |
| ci/test_broker.py | Modifier | Ajouter la caractérisation déterministe et les cas limites. |
| ci/test_build.py | Modifier | Vérifier le parcours Jenkins sur révisions synthétiques. |

### Signatures / Structures

Dans inspect_log(stage: str, code: int, output: bytes), traiter les tâches Gradle en échec au-delà du couple racine et foundation. Conserver le couple motif et détails. Dans failure_reason(failed, log), distinguer module fautif et consommateurs observés, potentiels ou inconnus selon les dépendances vérifiées. Employer des identifiants sûrs et bornés, sans recopier noms libres, symboles ou journaux. Ne pas déduire une arête de la seule présence du module. Préserver le build complet.

### Tests à implémenter

Rejouer inspect_log('quick', 1, b'> Task :gateway:compileJava FAILED') et comparer à foundation. Reproduire les listes tasks et failed vides puis exiger un ciblage sûr. Dans witness(repo, defect), dériver de gateway-green une compilation rouge. Après nettoyage, relire le motif par SHA avec verify_manifest(folder, row) et summary(folder, row, width). Exiger quick FAIL sans paquet, gateway-green PASS, ruptures Actor et foundation bien attribuées, erreur locale sans causalité inventée, nom inconnu expurgé et échecs multiples signalés comme ambigus.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-011-done.md après tests verts, critères validés et revue indépendante de qa_regression.

### Documentation

Transmettre à story-docs en français la lecture de l’identifiant du module et les limites d’attribution des consommateurs. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

# Tâche #012 - Story #026 : Distinguer chemin Vitest et avertissement

## Objectif

Accepter une suite Vitest verte dont le chemin contient warn ou warning tout en bloquant les diagnostics obligatoires.

## Contexte

- [Story 026](../story.md), C4 et CI-2. Base bf0c614 avec incrément local du cycle 002.
- [Fiche B09](../validation/20261223-0844-bf0c614/B09.md)
- Constats : B09
- Priorité : P1
- Responsable : fix_outillage
- Relecture : qa_regression
- Dépend de : Aucune
- Suivre la [conception](../cycles/002/conception.md), la [stratégie](../cycles/002/qualite.md) et le [protocole](../cycles/002/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Affiner la détection des avertissements web. |
| ci/broker.py | Consulter | Vérifier les contraintes de l’appel et les garanties existantes. |
| ci/test_broker.py | Modifier | Ajouter la caractérisation déterministe et les cas limites. |
| ci/test_build.py | Modifier | Vérifier le parcours Jenkins sur révisions synthétiques. |

### Signatures / Structures

Dans inspect_log(stage: str, code: int, output: bytes), après traitement ANSI, distinguer la partie chemin d’une ligne de résultat Vitest reconnue du texte de diagnostic. Ne pas exclure toute la ligne ou toute la sortie. Conserver les contrôles du code retour, des preuves manquantes, des suites incomplètes et des avertissements React. Préserver la traduction de verified en PASS dans Lane.handle.

### Tests à implémenter

Pour web et code 0, utiliser PASS tests/warning.test.tsx suivi de Tests 1 passed (1). Comparer au chemin ordinaire et à warn.test.tsx, avec et sans couleurs ANSI. Rejouer si disponible le témoin de 25 tests de build/fix02602-fixed.log selon la fiche. Exiger verified pour les sorties saines et mandatory warning avec Warning: ou not wrapped in act même en présence du chemin. Vérifier aussi un code non nul et un compteur incomplet. Sur Jenkins, conserver le refus historique en web, le témoin warning en quick et le nominal PASS. Contrôler après nettoyage le motif et l’absence de paquet sur refus.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-012-done.md après tests verts, critères validés et revue indépendante de qa_regression.

### Documentation

Transmettre à story-docs en français la distinction entre chemins de test et avertissements obligatoires. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

# Tâche #009 - Story #026 : Conserver le diagnostic après erreur de fermeture

## Objectif

Conserver le premier motif d’échec et sa durée quand le nettoyage échoue avant l’enregistrement.

## Contexte

- [Story 026](../story.md), C4 et CI-2. Base bf0c614 avec incrément local du cycle 002.
- [Fiche B07](../validation/20261223-0844-bf0c614/B07.md)
- Constats : B07
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/002/conception.md), la [stratégie](../cycles/002/qualite.md) et le [protocole](../cycles/002/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Rédiger en anglais code, commentaires, tests et messages de commit. Préserver les travaux locaux et les autres témoins. Aucun commit ni déploiement. Reproduire le constat avant correction et restituer les preuves si le risque est infirmé.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/broker.py | Modifier | Dissocier enregistrement du diagnostic et fermeture de la session. |
| ci/isolation.py | Consulter | Vérifier les contraintes de l’appel et les garanties existantes. |
| ci/test_broker.py | Modifier | Ajouter la caractérisation déterministe et les cas limites. |
| ci/test_build.py | Modifier | Vérifier le parcours Jenkins sur révisions synthétiques. |

### Signatures / Structures

Dans Lane.handle(self, request: Request, stop), protéger le résultat mesuré destiné à Evidence.record(name, status, duration, reason, details, package=...) contre une exception de Lane.release(). Signaler séparément l’échec de Sandbox.close() sans texte d’exception brut. Sécuriser les chemins d’erreur et de sortie de Lane.serve(self, stop) contre une seconde exception. Maintenir une reprise bornée des ressources possédées. Aucun paquet ni succès tant que le nettoyage reste incertain. Préserver la dernière garde de publication de la tâche #003.

### Tests à implémenter

Sur doublure, provoquer mandatory warning en quick puis un échec de fermeture transitoire, puis dans un essai distinct une panne persistante. Contrôler le motif initial FAIL et la durée avec une horloge déterministe, le signal de nettoyage et la continuité du service. Après retour du moteur et deux reprises, relire le manifeste inchangé sur ces faits. Exiger zéro étape aval, paquet ou ressource orpheline. Couvrir aussi la fermeture finale en erreur, la perte d’agent et une relance distincte réussie sur pile jetable.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_lost_agent
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-009-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français la distinction entre premier échec et erreur de nettoyage, avec les conditions de relance. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

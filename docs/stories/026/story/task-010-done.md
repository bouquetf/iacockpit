# Tâche #010 - Story #026 : Isoler la tentative qui suit une annulation

## Objectif

Permettre à une nouvelle tentative admise de démarrer une seule fois après annulation sur le même agent.

## Contexte

- [Story 026](../story.md), C1, C4 et CI-2. Base bf0c614 avec incrément local du cycle 002.
- [Fiche B08](../validation/20261223-0844-bf0c614/B08.md)
- Constats : B08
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
| ci/broker.py | Modifier | Réconcilier la session précédente avant la première étape suivante. |
| ci/jenkins/Jenkinsfile | Consulter | Vérifier les contraintes de l’appel et les garanties existantes. |
| ci/test_broker.py | Modifier | Ajouter la caractérisation déterministe et les cas limites. |
| ci/test_build.py | Modifier | Vérifier le parcours Jenkins sur révisions synthétiques. |

### Signatures / Structures

Conserver Request.parse(agent, message), Request.active(self, registry) et le canal propre à chaque agent. Dans Lane.handle(self, request: Request, stop), vérifier la demande B et établir séparément via registre et Jenkins la fin certaine de A. Une erreur de requête ne prouve pas cette fin. Motiver l’interruption dans le manifeste de A et nettoyer ses seules ressources avant de créer le dossier de B. Dans Lane.serve(self, stop), préserver le refus des rejeux et éviter qu’une demande invalide libère A. Aucun élargissement des droits ni changement de protocole.

### Tests à implémenter

Avec doublures déterministes puis sur Jenkins jetable, annuler A après quick PASS avant java. Envoyer quick de B sur le même agent en moins de 60 s puis rejouer. Exiger un seul démarrage de B, manifeste et SHA propres, A interrompue sans paquet, aucune confusion de réponse. Vérifier B sur l’autre agent, A encore active, fin incertaine, nettoyage en échec, requête expirée, non admise ou hors séquence. Aucun transfert de session en cas de doute. Contrôler la séparation après nettoyage.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins jetable du dépôt et CI_RUNNER_IMAGE approuvée selon ci/README.md. Utiliser uniquement des données synthétiques et la pile isolée. Exécuter le contrôle ciblé avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.AdmissionTests ci.test_build.BuildTests.test_lost_agent
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, code final 0, refus attendus motivés et six étapes nominales réussies jusqu’au paquet testé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur les fichiers concernés à empreintes vérifiées. Aucune régression, aucun test supprimé ou désactivé. En revalidation, relire avant nettoyage les XML Checkstyle main et test attendus par module et consigner les totaux d’erreurs et d’avertissements. Justifier les cas sans sources. Toute preuve obligatoire manquante bloque la validation.

Vérifier après nettoyage le motif et la durée à 80 et 120 colonnes, zéro étape dépendante exécutée après échec, zéro ressource orpheline et aucune divulgation entre tentatives. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Détection en moins de 60 s hors arrêt, au plus une exécution par branche et deux au total, 30 min cumulées maximum par tentative.

Joindre les preuves expurgées avant et après, SHA, versions, commandes, codes, durées, compteurs et limites. Seul le parent renomme en task-010-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre à story-docs en français le sort des deux tentatives et les cas où la transition reste bloquée. Attendre le GO pour actualiser le guide et le journal des changements. Aucun contrat HTTP modifié.

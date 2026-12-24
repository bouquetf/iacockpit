# Tâche #017 - Story #026 : Publier le manifeste sous lecture concurrente Windows

## Objectif

Garantir une publication atomique malgré une lecture courte. Après un refus durable, conserver le dernier manifeste valide et permettre une nouvelle écriture dès la libération du verrou.

## Contexte

- [Story 026](../story.md), C4 et CI-3, bf0c614 avec incrément local 005.
- [Fiche B14](../validation/20261224-1104-bf0c614/B14.md) et [index](../validation/20261224-1104-bf0c614/index.md).
- Constats : B14
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/005/conception.md), la [stratégie](../cycles/005/qualite.md) et le [protocole](../cycles/005/non-fonctionnel.md).

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour Gradle, compilation, tests et inspections, Java 25 dans les images. Écrire en anglais code, commentaires, tests, diagnostics et messages de commit. Préserver les valeurs échangées et régénérer les sources générées depuis leurs entrées. Aucun commit ni publication.

Traiter Windows en premier. Conserver les travaux 015 et 016 et leurs prompts. La suite 005 échoue à 80/81 avant la panne simulée. Examiner build/c505-suite.log aux lignes 1581 et 1626-1638 et chercher la première erreur du courtier pour la même tentative. Le rejeu isolé réussi et FileExistsError ne prouvent aucun lien causal. Corriger uniquement le défaut de publication reproduit. Signaler toute cause distincte séparément.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py | Modifier | Borner la publication et protéger le temporaire. |
| ci/isolation.py et ci/broker.py | Vérifier | Suivre Sandbox.prepare(config, guard), Lane.handle(request, stop) et Lane.serve(stop). Ajuster seulement si nécessaire pour conserver la première erreur expurgée. |
| ci/test_broker.py | Modifier | Compléter EvidenceTests et cibler AdmissionTests pour le courtier si nécessaire. |
| ci/test_build.py | Vérifier | Conserver les assertions et délais de BuildTests.test_lost_agent. |

### Signatures / Structures

Conserver write_json(path, value), le JSON déterministe, JSON_LIMIT de 64 Kio et le SHA-256 hexadécimal des octets publiés, renvoyé uniquement après remplacement réussi. Garder la création exclusive et le remplacement atomique. Borner les reprises des seuls refus transitoires par une échéance monotone et une attente limitée. Ne jamais supprimer la destination. Nettoyer uniquement le temporaire détenu, y compris après erreur d’écriture ou de fermeture. Distinguer une collision d’un résidu abandonné lors de recover_evidence(folder, row, *, agent=None).

Vérifier Evidence.save(*, blocked_by=None) et Evidence.record. Une seconde sauvegarde ou un nettoyage en erreur doit laisser identifiable le refus initial sans secret ni chemin privé. Maintenir le manifeste comme point de validation, sans promotion de rapport ou paquet non confirmé.

### Tests à implémenter

1. Avant correction, reprendre le scénario de build/c505-lock2.py sous Windows dans un répertoire temporaire neuf. Publier initial, garder manifest.json ouvert en rb pendant prepared, relire initial, fermer puis publier blocked. Caractériser le refus 5 puis la collision observée dans build/c505-lock.log. Ne pas réutiliser le dossier de preuve.
2. Simuler horloge et refus transitoires puis libérer aussi un vrai lecteur Windows après le premier refus avec synchronisation bornée. Exiger un succès dans la borne, uniquement des JSON complets et le hachage recalculé sur le fichier final.
3. Couvrir verrou persistant, erreur d’écriture et collision exclusive avec un temporaire tiers. Exiger refus borné et explicite, original intact, aucun résidu propre, contenu tiers intact et nouvelle publication possible après libération par le propriétaire. Vérifier la première erreur malgré une seconde panne, sans fuite, et la reprise idempotente sans promotion ni étape dépendante.

### Critère de fin - tests verts (obligatoire)

Depuis la racine sous Windows, Python 3.13, Git, Gradle 9.9.4. Avant et après correction, limiter les tests rapides aux entrées affectées.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_broker.EvidenceTests
```

Si le chemin du courtier change, compléter avec les tests rapides concernés, notamment `python -B -m unittest -v ci.test_broker.AdmissionTests.test_interrupted_package_publication`.

Après correction, une seule suite finale commune à 017, 016 et 015 sur le même état, sans rejeu lourd isolé des anciens ciblages ni de test_lost_agent. Utiliser Docker Linux avec Compose, Jenkins et PostgreSQL 17 jetables, CI_RUNNER_IMAGE approuvée selon ci/README.md et données synthétiques.

```powershell
python -B -u -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger testedSha sous 30 s avant arrêt réel de l’agent, redémarrage, FAILURE ou ABORTED, manifeste BLOCKED, aucun rapport ultérieur et nettoyage vérifié. Confirmer annulations avant et après expiration, seize refus et cinq essais complémentaires, isolation, six étapes nominales réussies et zéro ressource orpheline. Préserver la détection sous 60 s hors arrêt, une exécution active par branche et deux au total, 30 minutes cumulées par tentative, reprises incluses. Respecter 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation.

Exiger codes finaux 0, aucune régression, aucun test supprimé, ignoré ou affaibli. Conserver les contrôles obligatoires sans erreur ni avertissement, les XML Checkstyle par module avant nettoyage et les inspections Project Default avec avertissements faibles et empreintes vérifiées selon la politique regressions-v1. Documenter SHA, versions, commandes, durées, compteurs, preuves expurgées et limites. Toute preuve obligatoire manquante bloque la clôture. Seul le parent renomme en task-017-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre en français à story-docs le comportement après lecture concurrente et les limites en cas de verrou durable. Réserver le guide et le journal des changements au GO confirmé, éventuellement avec réserves facultatives. Aucun changement HTTP.

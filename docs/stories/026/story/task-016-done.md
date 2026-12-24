# Tâche #016 - Story #026 : Achever les seize refus et les cinq essais complémentaires de CI-2

## Objectif

Rendre le contrôle Jenkins reproductible sur le poste mesuré. Distinguer une tentative bloquée d'un défaut de nettoyage et vérifier les diagnostics des 21 essais.

## Contexte

- [Story 026](../story.md), C3, C4, C6 et CI-2. Base bf0c614 avec incrément local du cycle 004.
- [Fiche B13](../validation/20261224-0343-bf0c614/B13.md) et [mesures](../validation/20261224-0343-bf0c614/index.md).
- Constats : B13
- Priorité : P1
- Responsable : story_realisation
- Relecture : qa_robustesse
- Dépend de : Aucune
- Suivre la [conception](../cycles/004/conception.md), la [stratégie](../cycles/004/qualite.md) et le [protocole](../cycles/004/non-fonctionnel.md). Préserver le travail local de la tâche 015 sur B12, distinct de ce constat.

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. Utiliser le JDK 25 pour Gradle, la compilation, les tests et les inspections. Conserver Java 25 dans les images. Écrire en anglais code, commentaires, tests, diagnostics et messages de commit. Préserver les valeurs échangées et régénérer les sources générées depuis leurs entrées. Aucun commit ni publication.

Reproduire et mesurer avant modification. Après 700 s partagées, le rejeu isolé comptait douze refus terminés, historical et accessor actifs, foundation et gateway-red en file. L'appel prématuré à assert_clean masque cette situation. Le démontage n'a laissé aucun résidu observé. Si la cause est infirmée, restituer les preuves sans modifier le produit.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/test_build.py | Modifier | Borner les attentes de BuildTests.test_defects, conserver ses contrôles et tester le chemin d'expiration. |

### Signatures / Structures

Conserver le point d'entrée test_defects(self) et installation(timeout=1800). Répartir si nécessaire les admissions en lots bornés sur les deux références. Justifier leur taille et leurs délais par les mesures. Associer à chaque témoin son SHA et l'identifiant renvoyé par registry.admit(ref, sha). Après registry.reconcile(), vérifier dans registry.history() la présence et le résultat terminal de **chaque** identifiant attendu, même si l'historique contient déjà un lot précédent. Contrôler aussi l'inventaire global, sans omission ni doublon.

Utiliser une échéance monotone fixe par lot et borner aussi les attentes complémentaires de wait_result(self, registry, identifier). En cas d'expiration, signaler témoin, identifiant, SHA, dernier état et durée avant démontage, sans données privées. Conserver l'erreur initiale et rendre visible tout échec du nettoyage. En fin normale, attendre la fin de toutes les tentatives du lot avant assert_clean(broker.owner). Vérifier aussi après interruption l'absence de conteneur et réseau du propriétaire après démontage. Ne toucher à aucune ressource étrangère. Ne modifier ni les budgets produit ni le courtier.

### Tests à implémenter

1. Simuler avec horloge contrôlée un historique partiel, un lot précédent terminé et un témoin qui reste actif. Vérifier l'échec explicite à échéance, sans attente infinie ni faux succès. Couvrir aussi la fin normale et le nettoyage après interruption sur pile jetable.
2. Exiger seize FAILURE corrélés aux SHA, dont TRUST pour historical. Garder les tables cases et reasons avec leurs valeurs exactes. Vérifier java pour module-disabled, module-missing, module-masked, module-error, module-failure, module-link et red, contract pour drift, web pour historical et quick pour consumer, compile, warning, missing, accessor, foundation et gateway-red.
3. Après nettoyage, contrôler verify_manifest(path, row), testedSha, une seule étape FAIL, motif exact et durationMs positif. Vérifier les avertissements React historiques, le diagnostic :gateway:compileJava et la confidentialité des rapports quick. Exiger zéro dépendance exécutée après échec, étapes suivantes BLOCKED sans rapport, components vide et aucun package.tar. Vérifier avec summary(path, row, width) le statut, le motif et la durée à 80 et 120 colonnes sans débordement.
4. Exécuter également check_skipped_control(broker) et check_quick_diagnostics(submit). Conserver les cinq essais, leurs vérifications de SHA et de nettoyage et toutes les assertions de fichiers, confidentialité et résumés. Pour skipped, exiger le marqueur :gateway:checkstyleMain, :verifyRunnerStage et quick FAIL avec « missing required check ». Pour baseline avec rapport surdimensionné, exiger quick BLOCKED avec « report exceeds 64 KiB ». Pour react et failed-task, malgré exitCode nul, exiger quick FAIL avec « mandatory warning » et « failed task :test » respectivement, compteurs et tâches en échec cohérents. Pour ces quatre refus, aucune suite exécutée ni paquet. Pour gateway-green, exiger SUCCESS et PASS.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, utiliser Python 3.13, Git, Docker Linux avec Compose, Jenkins et PostgreSQL 17 jetables, CI_RUNNER_IMAGE locale approuvée selon ci/README.md. Utiliser uniquement des dépôts synthétiques et la pile isolée du projet. Exécuter le ciblage avant et après intervention puis la suite entière.

```powershell
.\gradlew.bat --version
python -B -m unittest -v ci.test_build.BuildTests.test_defects
python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build
```

Exiger Gradle 9.9.4, codes finaux 0, 16 + 5 essais vérifiés, six étapes nominales réussies jusqu'au paquet testé, zéro ressource orpheline, aucune régression ni assertion affaiblie, aucun test supprimé ou désactivé. Zéro erreur ou avertissement obligatoire, zéro diagnostic Project Default même faible sur le fichier modifié à empreinte vérifiée. En revalidation, relever avant nettoyage les compteurs des XML Checkstyle main et test par module et justifier les absences de sources. Toute preuve obligatoire manquante bloque la validation.

Conserver la détection en moins de 60 s hors arrêt, une exécution active par branche, deux au total et 30 minutes cumulées maximum par tentative, reprises incluses. Surveiller 4 CPU, 8 Gio de mémoire et 10 Gio temporaires par runner. Arrêter en cas de saturation. Fournir SHA, versions, commandes, codes, compteurs, mesures par lot et tentative, preuves expurgées du nettoyage avant et après correction et limites. Seul le parent renomme en task-016-done.md après tests verts, critères validés et revue indépendante de qa_robustesse.

### Documentation

Transmettre en français à story-docs la couverture réelle, la distinction entre attente et nettoyage et les limites de durée liées au poste. Aucun changement fonctionnel ou HTTP prévu. Réserver le guide et le journal des changements à la livraison après GO confirmé, éventuellement avec réserves facultatives.

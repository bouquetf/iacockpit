# Tâche #001 - Story #082 - Fournir et vérifier Git dans l’image du runner

- Priorité P1
- Dépend de : aucune
- Responsable : fix_outillage
- Relecteur : qa_architecture
- NFR: NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-W-001 NFR-W-002 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008

## Objectif

Satisfaire CA1 à CA4 de la [story](../story.md) selon la [conception](../conception.md),
la [matrice](../qualite.md) et les [exigences](../non-fonctionnel.md).

## Réalisation

1. Comparer les entrées contrôlées du profil de préparation approuvé à la
   révision à qualifier. Préserver le témoin #026 et son étiquette. Démontrer
   sur l’ancienne image que l’absence de Git est détectée. Employer une image
   et un projet Docker dédiés, avec des dépôts synthétiques.
2. Dans `ci/runner/Dockerfile`, intégrer le paquet Git minimal et ses
   dépendances vérifiées dans l’étage final. Contrôler une archive altérée et
   une origine non authentifiée. Ne retirer aucun contrôle de confiance.
3. Étendre la sonde et les tests sous `ci/runner` et `ci/test_runner.py`.
   Vérifier sous UID 1000 sans réseau un dépôt nu, `hash-object -w --stdin`
   et `cat-file blob`. Tester également le refus lorsque Git est inexécutable.
4. Décrire dans `ci/README.md` la préparation, les versions, les licences,
   la preuve de sélection de l’image et le retour à l’ancienne empreinte.
   Ne changer ni TEST ni Jenkins partagé. Ne pas reprendre les changements
   indépendants de traitement des rapports du brouillon historique.

## Vérification et fin

Exécuter `python -B -m unittest ci.test_runner ci.test_broker` puis, sur une
pile isolée, `quick`, `java` et la qualification complète du paquet avec le
navigateur. La sonde historique seule est insuffisante. Contrôler explicitement
les trois cas de #036, le même SHA, les rapports et le nettoyage selon la
matrice. Vérifier l’image réellement utilisée et préserver les anciennes
preuves. Documenter les résultats et limites sans secrets. Toute activation
du nouveau runner sur le service partagé reste hors de cette tâche.

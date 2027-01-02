# Reçu de la tâche 001 de #082

Réalisation locale sur `story/082-runner-git`, base `4406f0e`. Voir les
[mesures et empreintes](verification.json), les [missions](missions.json)
et la [matrice](non-fonctionnel.md). Auteur et reprise par fix_outillage,
deux lectures par qa_architecture et contrôle par qa_increment. Aucune
substitution. Les cinq fichiers relus sont `ci/runner/Dockerfile`,
`ci/runner/prepare.py`, `ci/runner/probe.py`, `ci/test_runner.py` et
`ci/README.md`. [Prompt conservé](../../story/task-001-done.md).

## Exécution et preuves

- CA1, NFR-S-002, NFR-S-004, NFR-S-006. L’image doit contenir Git vérifié.
  `python -B -m ci.runner.prepare --profile current` a réussi (0) avec
  cache local approuvé, 26 couches conservées plus une, Git Debian
  1:2.39.5-0+deb12u3. Les 25 archives correspondent aux versions installées.
  L’index APT synthétique non signé est refusé (100), une archive modifiée
  échoue au contrôle SHA-256 et une dérive de web/package.json arrête la
  préparation des tests (1). Aucun nouveau téléchargement à froid démontré.
  La construction précède la correction du contrôle d’étiquette. Recette
  et image identiques. La préparation corrigée sur étiquette occupée
  refuse avant construction (1). Aucun marqueur SYNTHETIC_MARKER dans
  les six rapports. Les tests du courtier vérifient les refus expurgés.
- CA2, NFR-R-004. `python -B -m ci.runner.probe --profile current --git-only`
  réussit (0). Même sonde sur la base sans Git, refus (42). Écriture et
  relecture d’un objet synthétique dans un dépôt nu, UID 1000, sans réseau.
  Le profil courant refuse `--witness skipped` (1) avant Docker.
- CA3, NFR-Q-001, NFR-Q-006, NFR-Q-009. Exiger zéro omission.
  `python -B -m unittest ci.test_runner ci.test_broker` (0), 111 tests.
  `git diff --check` (0), analyse syntaxique Python réussie. La lecture
  indépendante confirme la séparation préparation/sonde, une sonde unique
  et des profils explicites sans abstraction supplémentaire. Un avertissement
  statique et un JVM déjà présents sur la référence, aucun nouveau. Pas
  d’inspection IDE. Le profil historique peut refuser une étiquette occupée
  après construction. Réutiliser le témoin existant. Réserver la préparation
  à un seul opérateur car la vérification d’étiquette n’est pas atomique.
- CA3–4, NFR-C-002, NFR-C-003, NFR-C-010, NFR-C-011. Pile isolée, un
  essai Docker de 349 s puis une seule admission master dans le cluster
  dédié. Inventaires de l’essai avant et après identiques, aucun conteneur,
  réseau ou volume résiduel. Les tests du courtier contrôlent les conflits
  entre agents et branches. Aucun essai de charge simultanée sur ce cluster.
- CA3–4, NFR-C-006, NFR-C-007, NFR-C-008. Les trois cas Git nommés dans
  `trial.gitTests` ont réussi sur la même révision que le build Jenkins
  isolé iacockpit-master n° 1. Six étapes réussies, 244 tests Java,
  PostgreSQL 17 et JDK 25, 101 web et 45 navigateur, 13 audits. Empreinte
  `tools.image` vérifiée, six rapports et paquet relus, contrôles hors
  ligne aux largeurs 80 et 120 réussis. L’ancienne image et ses preuves
  restent distinctes. Le [guide](../../../../../ci/README.md) décrit le retour.
- CA1–4, NFR-W-001, NFR-W-002, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008.
  `python -B tools/workflow.py --story 082` (0), contrôle des missions
  réussi. Relecture de l’empreinte 916fb2783c, reprise des contrôles
  ciblés, puis une seule réservation finale. Les mesures de l’image
  identique sont conservées séparément des tests du code local. Jenkins a
  qualifié les sources master sur cette image. Aucun commit de #082 testé
  à distance. Aucune activation partagée, promotion ni publication.

# Tâche #001 - Story #071 - Outiller et tester la migration Jenkins

## Objectif
Prouver la restauration conjointe et la conservation des pièces TEST sur copies isolées.

## Contexte
- Constats : J01 J02 J03
- Fiches de validation · [J01](../validation/2026-12-29-122036-7700bd5/J01.md), [J02](../validation/2026-12-29-122036-7700bd5/J02.md), [J03](../validation/2026-12-29-122036-7700bd5/J03.md)
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais, JDK 25. Aucun commit ni publication. Préserver les travaux existants.
Réaliser les outils opérationnels et tests C1 à C7 selon la conception. Intégrer le diagnostic en lecture seule, la sauvegarde, la reprise, la vérification des preuves et la simulation de retrait. Préserver les jobs étrangers. Documenter les commandes et limites dans ci/README.md. Aucun changement sur les instances réelles. Chemins autorisés dans ci.

## Critère de fin - tests verts
C1 et C2. Comparer scripts chargés, inventaire et attribution sur ancienne configuration, deux qualifications dont une active et un témoin étranger.
C3 et C4. Sur copie synthétique isolée, interrompre après sauvegarde puis modification, restaurer, rejouer deux fois et comparer les historiques, files et rapports.
C5 à C7. Vérifier branche verte, branche rouge sans promotion et master intégré, unicité des admissions après recréation, refus de retrait si activité ou preuve manquante. Comparer les inventaires et contrôler un observateur, un contrôleur local sans exécuteur et deux agents mono-exécuteurs.
Exécuter python -B -m unittest ci.test_ci ci.test_sync et les nouveaux tests, puis les suites cluster et qualification sur piles réservées. Exiger les preuves réelles séparément avant validation.
Cette tâche valide les outils sur fixtures et copies isolées. La recette permanente relève de 002.
Fournir commandes, codes, résultats, effets visibles et limites pour story-docs.

### Fichiers concernés
ci/migration_backup.py, ci/migration_inventory.py, ci/migration.py, ci/test_migration.py et ci/test_cluster.py dans le mandat initial.

### Signatures / Structures
controller_archive(path, jobs), history(home, data), bundle(root) et simulate(backup, fingerprint, report, data).

### Tests à implémenter
Identifier le champ divergent J01 sans journaliser le XML. Refuser toute altération réelle. Pour J02, accepter les pièces TEST complètes et refuser les revues requises absentes ou substituées. Après ces deux vérifications, démontrer J03 sur l’état initial avec restauration du registre et du volume, deux qualifications et un témoin.

### Critère de fin - tests verts
Sur piles jetables réservées, depuis la racine, exécuter python -B -m unittest ci.test_migration ci.test_ci ci.test_sync ci.test_cluster ci.test_qualification sans échec ni test ignoré. La reprise du cycle 001 est consommée. Attendre une décision avant toute correction.

### Documentation
Rapprocher ci/README.md des résultats observés et joindre les preuves expurgées au reçu.

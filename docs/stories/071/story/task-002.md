# Tâche #002 - Story #071 - Vérifier la bascule permanente

## Objectif
Établir la recette permanente après validation de 001 et accord explicite.

## Contexte
- Constats : J04
- Fiches de validation · [J04](../validation/2026-12-29-122036-7700bd5/J04.md)
- Dépend de : Tâche #001
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1
- NFR: NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais, JDK 25. Aucun commit ni publication. Préserver les travaux existants.
Après autorisation explicite de la bascule et des ressources, exécuter la procédure vérifiée sur le périmètre approuvé, garder les preuves expurgées et différer tout retrait sans nouvel accord. Ne changer aucun fichier produit. Preuves de recette pour C1 à C7.

## Critère de fin - tests verts
C1 et C2. Comparer scripts chargés, inventaire et attribution sur ancienne configuration, deux qualifications dont une active et un témoin étranger.
C3 et C4. Sur copie synthétique isolée, interrompre après sauvegarde puis modification, restaurer, rejouer deux fois et comparer les historiques, files et rapports.
C5 à C7. Vérifier branche verte, branche rouge sans promotion et master intégré, unicité des admissions après recréation, refus de retrait si activité ou preuve manquante. Comparer les inventaires et contrôler un observateur, un contrôleur local sans exécuteur et deux agents mono-exécuteurs.
Exécuter python -B -m unittest ci.test_ci ci.test_sync et les nouveaux tests, puis les suites cluster et qualification sur piles réservées. Exiger les preuves réelles séparément avant validation.

Fournir commandes, codes, résultats, effets visibles et limites pour story-docs.

### Fichiers concernés
Preuves expurgées de recette uniquement. Suivre ci/README.md sans modification produit.

### Signatures / Structures
Consulter python -B -m ci.migration --help à la racine. Rapprocher les inventaires inspect et rest, les reçus verify et la simulation selon le guide CI.

### Tests à implémenter
Vérifier J04 sur les trois SHA et les deux états du contrôleur. Vérifier les intervalles par branche, le pic global et l’isolation. Refuser toute promotion du rouge, toute perte d’historique ou double admission. Différer le retrait au moindre doute.

### Critère de fin - tests verts
Vérifier le résultat complet de python -B -m unittest ci.test_migration ci.test_ci ci.test_sync ci.test_cluster ci.test_qualification sur piles réservées pour 001. Exiger les reçus de la cible autorisée et l’accord distinct de retrait.

### Documentation
Conserver les inventaires, les résultats et les décisions de conservation expurgés avec le reçu.

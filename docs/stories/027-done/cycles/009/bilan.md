# Story 027 – cycle 009 – NO GO, PAUSE

26 décembre 2026, 00 h 26 à 01 h 03, environ 37 minutes. Tentative 1 sur 2. Le [résultat](resultat.json) et l’[audit indépendant](../../validation/2026-12-26-0100-97325e7/index.md) confirment les quatre blocages P0 récurrents. La pause tient aux preuves externes manquantes. Le budget de la série reste disponible. Aucune nouvelle fiche bloquante. Les tâches 004 et 003 sont réutilisées.

## Valeur et réalisation

La story doit garantir que le paquet promu correspond aux contrôles réalisés. Depuis le [cycle 008](../008/bilan.md), un contrôle reproductible permet de préparer une décision d’équivalence et de refuser un dossier incomplet ou modifié. Le paquet reste sans qualification. Branche story/027-evidence, base et HEAD 97325e7bd8df14c89da8e64073d6458e58071605, travaux locaux non publiés.

La [tâche 008](task-008.md) est terminée après une reprise ciblée. Le nouvel outil rapproche deux inventaires, les exports directs et les preuves complémentaires, puis vérifie leurs empreintes et une décision reçue séparément. La relecture a fait ressortir un désaccord sur les renommages avec modification. Reproduction sur un dépôt temporaire, correction puis relecture favorable. Un désaccord de classement interdit désormais la qualification. Les conditions de promotion restent inchangées. Le contrôle automatisé ne peut authentifier le réviseur ni confirmer seul la fidélité aux originaux.

## Vérifications et limites

Sous Python 3.13.7, une assertion de test incorrecte à la première passe a été corrigée. Après reprise, 41 tests ciblés en 130,486 s, 67 tests tools en 120,396 s et 17 en isolation en 39,581 s, tous réussis. Ces suites se recouvrent. Avant reprise, 39 tests du registre et de la promotion en 22,452 s, réussis. Commandes et empreintes dans le [reçu](task-008.md). Le [suivi](suivi.md) et les [mandats](missions.json) indiquent les fenêtres et budgets. Les durées individuelles de a8, i8, r8, a8b et r8b ne sont pas établies. Aucun dépassement observé.

Essai temporaire avant audit sur les 16 fichiers filtrés de chaque version. Huit XML, verrou npm, six scripts Kotlin et un fichier Java sous JDK 25. Vérifications de structure et syntaxe réussies sur les originaux, erreurs détectées sur les témoins invalides. Ces éléments partiels ne démontrent ni le typage ni la couverture des inspections. Le brouillon sans approbation a été refusé avec le code 2, aucune sortie de qualification. Les modifications documentaires rendent les inventaires antérieurs caducs. Régénérer le dossier privé à chaque changement selon le [guide technique](../../../../guides/workflow.md#préparer-et-vérifier-une-équivalence-dinspection-jetbrains). Ne jamais approuver le brouillon incomplet.

N1 partiel, N2 bloqué. Aucune nouvelle inspection IDE, exécution Jenkins ni validation navigateur. N3 automatique et N4 restent documentés sur six essais historiques du cycle 006 seulement, 47 cas et 14 contrôles axe chacun, phases de 233 à 356 s. Aucune publication fonctionnelle, aucun commit ni déploiement.

## Reprise proposée

1. [004, D01](../../story/task-004-done.md), P0, fix_outillage et qa_statique. Obtenir les exports bruts sur les deux versions gelées et les preuves de couverture par règle et occurrence, ou documenter une équivalence exhaustive. Justifier les filtres et niveaux Grazie, conserver les doublons HTML. Faire vérifier les originaux et la décision par un réviseur indépendant habilité, avec empreinte transmise séparément. Après contrôle d’isolement et des mandats, renouveler les cinq paires sans attente ni régression. Voir les [conditions détaillées](task-004.md).
2. [003](../../story/task-003-done.md), P0, story_realisation et qa_nonfunctional, [suspendue](task-003.md) jusqu’à 004. Terminer B03 et B04 sur la combinaison réelle, y compris les refus. Employer les inventaires de la tentative Jenkins pour une combinaison synthétique, sans assouplir les protections de la branche linéaire.
3. En toute fin, [contrôles manuels](../003/validation-manuelle.md) sur ce même paquet, zoom natif à 200 %, lecteur d’écran, clavier, focus, contraste et 16 résultats indéterminés. Authentifier la revue indépendante B05.

Maintenir la pause en attendant des pièces nouvelles. Le prochain objectif proposé est la qualification des preuves de 004 sur cette branche. Une reprise exige un choix explicite. Aucun de ces quatre blocages ne peut être reporté après livraison.

Des préparatifs distincts sur copies synthétiques peuvent avancer sous mandat séparé avant la qualification finale. Isoler les erreurs 503 et 412 à 320 px, refuser un rapport du mauvais SHA et contrôler les bilans à 80 et 120 colonnes. Ces essais ne clôturent pas 003. L’écriture atomique du brouillon et les mesures à grande échelle restent facultatives.

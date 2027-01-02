# Validation de la story 064 - GO avec réserves

Les cinq critères sont vérifiés sur le candidat local 9cecf5db. La suite finale compte 236 succès sans omission. B05 est résolu. Les réserves facultatives concernent la maintenance, la capacité, deux scénarios de test complémentaires et les traces du premier essai Windows.

## Candidat et contrôles préalables

Audit du 30 décembre 2026 sur la [story 064](../../story.md) entière, selon le [plan 004](../../cycles/004/plan.json). Branche story/064, HEAD, base et base commune `a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec`. Aucun changement indexé. Quatre fichiers suivis modifiés (CHANGELOG.md, docs/guides/deploiement-local.md, tools/deploy_local.py et tools/test_deploy_local.py). Sur les 75 ajouts locaux à l'ouverture, sept scripts de tools sont indispensables à la revue ou aux tests (recovery.py, recovery_store.py, recovery_postgres.py, recovery_drill.py, recovery_capture_probe.py, test_recovery.py, test_recovery_contracts.py). Le reste porte sur le guide fonctionnel et les pièces de la story. Le guide et le journal préexistent à cet audit.

R31 `9cecf5db1d53cf7053ca15468527d10c2fc1f6949d9de07dfc03fb74b1ace499`. Les 53 entrées applicatives, 48 de qualité et 14 de suivi de build/iac064/c4/demande.json concordent. Rétablir en mémoire le seul nom de tâche 006 reproduit r30 `bca0c81b7ba589b269990329e15a63688aae6721818db0ee46901c034dbf1f3d`. Empreinte du contenu 0c3f0f72 conforme au plan. Vérification croisée avec qa_perimetre. Les rapports et registres de cycle sont hors de ces 115 entrées. Le contrôle complémentaire relève les mêmes empreintes abrégées qu'en 003 pour le journal 4722e43c, le guide fonctionnel 88792811 et ci/deployment_runtime.py f0630efa. Par rapport à before.json, seuls les quatre fichiers mandatés pour 008 et les noms de 006 et 008 diffèrent hors du dossier de cycle.

## Contrats et régressions

Les chemins Python partent de tools. Les [quatre constats de 001](../20261230-0043-a9f96ce/index.md) corrigés en 002 restent couverts. B01 et B02 par test_recovery.py 530-571 et 627-658 (contrôle du volume et du paquet), B03 par les lignes 383-395 et 459-483 (identité de l'image), B04 par les lignes 120-262 et test_recovery_contracts.py 383-435 (réponse perdue et nettoyage ciblé). Les quatre parcours de reçu de déploiement sont vérifiés à l'émission aux lignes 309-349. Aucun lecteur produit de receipt.json.

[B05](../20261230-0229-a9f96ce/B05.md) a été reproduit en début de cycle, huit faux succès dans une méthode, 11/12 et code 1. Le [reçu 008](../../cycles/004/task-008.md) explique l'abandon de r28 et la correction des doubles. Le [reçu 006](../../cycles/004/task-006.md) confirme la conservation des douze tests et l'ajout de deux. Sur r31, test_recovery_contracts.py 101-153 et 188-247 recalcule la référence après chaque substitution ou omission et contrôle le code 1, le message non vide, l'absence de succès, de marqueur privé et d'appels de création ainsi que l'intégrité de la copie, du pointeur et du témoin. Les deux provenances valides redémarrent. Les écarts de contenu bien formés restent vérifiés après chargement. Les empreintes détectent un écart avec la référence sans authentifier l'origine.

## Critères et couverture

Les avis métier et couverture ont été rapprochés de la [conception](../../conception.md), de la [matrice](../../qualite.md) et du [protocole](../../non-fonctionnel.md).

| Critère et tâches | Situation, risque et résultat exigé | Observation r31 et preuve |
|---|---|---|
| CA1 · 001, 004, 006, 007, 008 | Sur installation identifiée, capturer un état cohérent malgré une mutation SQL | recovery.py 241-298 et recovery_postgres.py 123-153. Verrou SHARE, deux instantanés et trois lectures de catalogue. Mutation bloquée dans recovery_drill.py 73-87, version et inventaire vérifiés par test_recovery_contracts.py 71-91. |
| CA2 · 001, 005 | Garder la copie privée hors montages, CI et TEST. La préserver au nettoyage | recovery.py 70-87, recovery_store.py 28-74, test_recovery.py 276-319. Refus des droits et emplacements inadéquats. Lecture et suppression du témoin refusées puis nettoyage dans recovery_drill.py 99-126. |
| CA3 · 001, 005, 007 | Sur PostgreSQL vierge isolé, récupérer les données sans modifier la source, y compris au redémarrage | recovery_postgres.py 318-338, recovery_drill.py 60-70 et 129-155. Deux projets, action commune, liens, état, planification et historique contrôlés. Lignes, séquence et catalogue comparés avant et après redémarrage, source inchangée puis A récupérée sans source. |
| CA4 · 001, 005, 006, 008 | Refuser les copies incompatibles, conserver A si B échoue | recovery_store.py 116-173 et recovery_postgres.py 300-320. Refus avant création des manifestes mal typés ou incomplets, interruption après export de B, reprise de A. test_recovery.py 396-440, 577-609 et contrats B05 ci-dessus. |
| CA5 · 001, 002, 003, 006 | Empêcher le remplacement si une source persistante est inconnue, y compris au premier démarrage | recovery.py 124-238 et 301-321, deploy_local.py 146-179. Montages, paquet et migrations vérifiés, refus sur doubles dans test_deploy_local.py 124-189 et test_recovery.py 484-571, 627-668. |

Le [guide technique](../../../../guides/deploiement-local.md#reprendre-sur-un-poste-vierge) décrit le transfert de verified.json et de sa génération dans un dossier privé sur poste vierge puis la commande restore. La cible isolée reste disponible. La bascule relève de #065. La recette synthétique ne qualifie ni une installation personnelle ni un paquet promu.

## Exécutions et diagnostics

Le parent a exécuté les commandes depuis la racine sur Windows x64, CPython 3.13.7. Rapports dans build/iac064/c4, sous le nom complet du candidat pour les contrôles rapides. Voir les [preuves expurgées](../../cycles/004/preuves.json) et le [suivi](../../cycles/004/suivi.md).

| Commande ou méthode | Code | Erreurs / avertissements | Résultat et preuve |
|---|---|---|---|
| CPython, profil compile-default-warnings-all, compilation en mémoire par compile.py | individuel inconnu | 0 / 0 | référence 36 puis candidat 43 scripts tools/*.py, reference.json et candidate.json complets |
| `python -B tools/validation_summary.py --target a9f96ce --policy errors-v1 --reports build/iac064/c4/reference.json build/iac064/c4/candidate.json` | 0 | 0 / 0 | summary.json pass resume, comparaison complète 09a148c6ea90cbb6711fbeb912f8eb0231d7267ae199b29785a86e2f673d0523, zéro dans les cinq classes new, worsened, unchanged, improved et resolved puisque les deux listes sont vides |
| `python -B -W error -c …` compilation des neuf scripts recovery et deploy_local | 0 | 0 / 0 | lint.json, 104 ms |
| `python -B tools/workflow.py --story 064` | 0 | 0 / format historique | links.json, 302 ms, rapprochement NFR manuel |
| `python -B -m unittest discover -s tools -p <module>.py` | 0 chacun | 0 / non mesurés | test_recovery_contracts 14/14 en 3 756 ms, test_recovery 33/33 en 21 517 ms, test_deploy_local 16/16 en 586 ms. contracts.json, unit.json et workflow.json |
| `python -B build/iac064/c4/drill2.py`, appelle recovery_drill.py | 0 | 0 / non mesurés | drill-9cecf5db…json, 39 861 ms, témoin inchangé, inventaires iac064 vides avant et après |
| `python -B -m build.iac064.c4.controls final`, lance `python -B -m unittest discover -s tools` | 0 | 0 / non mesurés | final.json sur réservation r32 du même candidat, 236/236 en 265,710 s de tests, 266 193 ms écoulées, aucune omission |
| JetBrains, recommandé | inconnu | inconnus, y compris faibles | Non mesuré. Aucun outil séparé de typage ou de lint Python prévu. |

Les 63 contrôles ciblés font partie des 236 tests de la finale. Les huit empreintes des rapports concordent avec les fichiers locaux. Première comparaison suspendue pour évolution du registre et du suivi durant la collecte. Après notification de stabilisation, nouvelle collecte puis reprise unique sur accord du parent. Empreintes CPython sur a9f96ce, référence `91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef`, candidat `db2cc232983931349b4ac55226c40d6668dbe52a7c74510ab0a81085c72f045d`. Les ajouts ultérieurs aux rapports de coordination sont hors périmètre Python.

## Exigences non fonctionnelles

Rapprochement manuel avec la [spécification, lignes 144 et 171](../../../../specification/specification.md), les [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md) et la [séparation de TEST](../../../../specification/ci-cd-locale.md). Une recette, un écrivain concurrent, sans préchauffage dédié. PostgreSQL 17 sous Docker local 29.9.2, ressources iac064 hors réseau, sans port publié. La base et le catalogue partagent un conteneur source dans la recette. Les migrations sont celles du dépôt. Le registre Flyway et les références Git sont synthétiques.

| Exigences | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001, NFR-A-004, NFR-E-001 | CA1-4 · 001, 005, 006, 008 | Sur poste, commandes au clavier et erreurs textuelles sans dépendance à la couleur. recovery.py 324-367, test_recovery.py 319-332 et contrats 101-115. |
| NFR-S-002, NFR-S-004 | CA2-4 · 001, 005, 006, 008 | Opération et résultat corrélés sans marqueur privé sur les succès et refus contrôlés. test_recovery.py 218-262, 319-332 et contrats 101-137, 291-349. |
| NFR-S-006, NFR-C-010 | CA2-4 · 001, 005, 006, 007 | Isolement sur données fictives, TEST sans lecture ni suppression, témoin inchangé selon la recette. |
| NFR-C-011 | CA2-4 · 001, 005, 006 | Zéro volume ou conteneur de recette résiduel. Perte de réponse réconciliée sans retrait d'une cible conservée, test_recovery.py 120-217. Distinguer les traces du premier essai Windows détaillées ci-dessous. |
| NFR-R-001, NFR-R-002 | CA3-4 · 001, 005, 006 | Publication atomique de la seule génération vérifiée, précédente intacte si échec. Pas de second effet sur une cible conservée avec la même identité, test_recovery.py 144-166, 415-429. Une restauration distincte garde sa propre cible. |
| NFR-R-003 | CA1 · 001, 004, 007 | Verrou commun et écriture bloquée, test_recovery.py 276-284 et recovery_drill.py 73-87. |
| NFR-R-004, NFR-R-005 | CA3-5 · 001-006, 008 | Diagnostic et reprise après interruption, refus B05, récupération de A et contrôle au redémarrage. Voir CA3-4 et contrats 383-435, blocage des sources non couvertes dans test_deploy_local.py 118-189. |
| NFR-Q-001 | Tous · 001-008 | Aucune nouvelle erreur de compilation, comparaison errors-v1 ci-dessus. |
| NFR-Q-006, NFR-Q-007 | Tous · 001-008 | Revue de conception ci-dessous, pas de cycle ou dépendance interdite identifié. |
| NFR-Q-009 | CA1, CA3-5 · 001-008 | Tests de régression des corrections B01-05. Avant/après dans les reçus de 002 et 004 et contrôles r31. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | Tous · 001-008 | Critères reliés aux sources, exclusions justifiées, aucun seuil supplémentaire. Mesures exploratoires de 003 conservées séparément. |
| NFR-W-005, NFR-W-007, NFR-W-008 | Tous · 001-008 | Assertions relues, contrôles ciblés des tâches puis suite complète réservée sur le candidat vérifié. Réemploi des rapports du parent sans exécution parallèle par les lecteurs. |
| NFR-W-009 | CA2 · 001 | Affichage du chemin du reçu déjà présent à la base dans deploy_local.py, suivi dans les [limites de 002](../../cycles/002/limites.md). |

UI non applicable. La CLI n'ajoute aucun écran, transition de focus, navigateur, état web, action au pointeur ou contrat HTTP. A2, A3, A5, A7, A11 et E5-7 ne concernent aucun parcours modifié. Pas de modification des droits métier, de la passerelle ou de l'isolation par projet (S1, S3, S7), de la concurrence Jenkins ou des preuves de promotion CI (C2, C3, C6-8). Aucun changement de Java, de client généré, du paquet applicatif ou de migration. Gradle, Checkstyle, ESLint, Playwright et packaging hors périmètre.

## Conception et risques secondaires

- **SOLID.** Le stockage et la publication atomique, l'accès PostgreSQL et l'orchestration ont des responsabilités distinctes. Les listes fermées répondent au refus des sources inconnues. L'extension d'un format nécessite une évolution coordonnée des lecteurs et producteurs. Les doubles des incidents respectent les interfaces sollicitées. Trial utilise seulement le nommage et le retrait de Runtime. Les contextes fresh et restored rendent un identifiant. Les imports de deploy_local vers recovery, recovery_postgres puis recovery_store restent sans cycle. Couplage direct de deploy_local à recovery.pg pour Docker.
- **DRY.** Les exclusions du format 1 sont répétées dans recovery.py 46,291 et recovery_store.py 133. Les règles de liste des volumes sont répétées dans recovery.py 313-316 et recovery_postgres.py 179-183. À une prochaine évolution, partager les exclusions et réutiliser volume_exists, en conservant les oracles de test indépendants. Une divergence bloquerait des captures valides.
- **KISS et YAGNI.** Les contextes délimitent la durée des verrous et des cibles. La vérification préalable et la comparaison après chargement ont des rôles distincts et testés. Les cibles temporaires et conservées répondent à deux usages réels. Ni abstraction spéculative ni extension de dépendance identifiée.
- Code, tests et commentaires modifiés en anglais, guides en français. Si une application installée est arrêtée, la capture peut échouer après le plan, avant remplacement. Conserver l'image d'origine en marche comme indiqué dans le guide technique ligne 55. La note [limites](../../limites.md) décrit encore B05 au présent pour 003. La mettre à jour avec le guide et le journal seulement après avis favorable.
- **Capacité.** Quatre instantanés de neuf tables, dont deux sous verrou, impliquent 36 agrégations triées d'après recovery_postgres.py 106-119 et 318-338. Une table large peut saturer la mémoire. Prévoir le dump et trois archives en plus des générations conservées. Les captures interrompues peuvent laisser des dossiers partiels. Surveiller attente, espace et mémoire avant d'étendre les volumes. Les [mesures de 003](../../cycles/003/mesures.json) sont historiques, un essai par taille, 2,412 à 2,992 s d'attente et 87,9 à 187,1 Mio au maximum côté source. Aucun seuil produit, aucune mesure équivalente revendiquée sur r31. La durée de la recette ne mesure pas celle du verrou.
- Limites inchangées de la [procédure](../../limites.md). Administrateurs locaux de confiance, copie en clair, configuration standard, suspension des écritures externes du catalogue, réconciliation distincte possible en cas de création tardive. Aucune modification demandée sur ces points.

## Avis indépendants

Le [registre](../../cycles/004/missions.json) a été contrôlé par `python -B tools/workflow.py --missions docs/stories/064/cycles/004/missions.json` avant chaque lancement et avant décision. Contextes vierges distincts, instructions TOML transmises, pas de sous-délégation par les lecteurs. Les exécutions ont été réservées au parent. Les seuls écrits de cette coordination sont le registre, le suivi et cet index. La synthèse expurgée des preuves vient du parent. Aucun changement de source ou de test pendant l'audit.

- Vague 1, qa_perimetre et qa_metier confirment l'identité, la procédure et la traçabilité avant la recette.
- Vague 2, qa_regression, qa_architecture, qa_robustesse et qa_performance ne constatent aucun blocage. Les réserves de conception et de capacité figurent ci-dessus. qa_securite confirme les protections attendues sur les preuves locales, sans sondage ni interruption.
- Vague 3, qa_couverture confirme les oracles des cinq critères. Ajouter ultérieurement sur doubles un cas d'application arrêtée et une panne d'espace pendant le dump, avec refus, absence de bascule et conservation de A. La dérive de catalogue est simulée. La recette passe par capture et ne déroule pas la chaîne Compose entière.
- Vague 4, qa_statique confirme la couverture des 43 fichiers Python et qa_execution les 53 entrées applicatives, les huit rapports et les résultats de la recette et de la finale. Les alertes faibles IDE sont inconnues. Le contrôle nommé lint est une compilation avec avertissements traités en erreurs.
- qa_nonfunctional confirme les seuils de la matrice. Une réserve de nettoyage distincte concerne huit répertoires temporaires vides hors dépôt, créés lors du premier essai Windows avant r31. La revue automatique a refusé leur retrait pour préserver les traces. Le parent a vérifié leur vacuité en lecture seule. Aucun contenu métier ni effet sur Docker constaté. Différer tout retrait jusqu'à autorisation. La vague 5 est sans objet en audit.
- Vague 6, qa_trace confirme la couverture des 17 obligations produit, des règles W1-5 et W7-9 et des cinq critères. Les causes de 002 restent couvertes, celle de 003 est levée sur r31. Les huit rapports et 53 entrées produit concordent indépendamment.
- qa_governance confirme la séparation des auteurs et lecteurs, les avis sur r29 et r30 et le respect du mandat. Le suivi rectifie le décompte initial à 71 fichiers selon before.json. L'isolation effective, le coût et les appels externes ne peuvent être établis par le registre seul.
- qa_synthese recommande un GO avec réserves facultatives. La coordination confirme cet avis après contrôle des 115 entrées, des huit rapports et des missions. Conserver les preuves, actualiser la documentation sur ce verdict et surveiller espace disponible, temps de blocage et mémoire.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucune fiche ouverte, aucune tâche à créer ou à réemployer. Les réserves sont facultatives. La validation porte sur le candidat local et ne vaut aucune autorisation de publication, de fusion ou de déploiement.

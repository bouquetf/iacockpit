# Story 071 - GO avec réserves

Le 29 décembre 2026, audit complet de la [story 071](../../story.md). Les deux pipelines permanents ont produit les résultats attendus. Les historiques sont conservés et les 27 volumes retirés correspondent à l’inventaire autorisé. Les réserves portent sur le suivi des témoins pendant le redémarrage de l’hôte et sur une variation XML du job désactivé. Aucune action sur les installations n’est autorisée par cet avis.

## Périmètre et méthode

Racine .worktrees/closure071, branche closure/071. Base produit et base commune `8b40443b8ae32f227c7555b0873e4f2d39cd1de0`, HEAD et base documentaire `8eb77e1ef95d072d574dbf57ff3028b689205c57`. Vague 1, qa_perimetre et qa_metier. Entre les deux commits, 56 ajouts et quatre modifications. Les onze fichiers CI couvrent la CLI, l’inventaire, la sauvegarde, la recette, la configuration Jenkins, la fixture, les tests et le [guide CI](../../../../../ci/README.md#L24). Le reste appartient à la story. Avant audit, index Git vide, tâche 002 renommée à contenu constant et douze pièces non suivies dans le cycle 004. Aucun changement étranger détecté.

Sources de décision, [plan errors-v1](../../cycles/004/plan.json), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md) et [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md). Lecture locale de reçus expurgés. Les archives privées, services, contenus personnels et conversations d’autorisation n’ont pas été consultés.

## Critères et couverture

001 désigne les copies isolées et 002 la recette réelle. T et K indiquent les lignes de ci/test_migration.py et ci/test_cluster.py sur HEAD. Voir les [contrôles 001](../../cycles/003/task-001.md), le [compte rendu 002](../../cycles/004/task-002.md) et le [reçu permanent](../../cycles/004/receipt.json).

| Critère | Risque et résultat attendu | Observation et preuve |
|---|---|---|
| C1 | Lire sans modifier la file et reconnaître les sondes | Après le 403 anonyme, inventaire autorisé v4, 65 tentatives et trois jobs de métadonnées. Deux scripts actifs de construction après bascule. T153, T399, K230, reçu lignes 100–141 et 216–245 |
| C2 | Attribuer par provenance et montages avant toute décision | T168, T422. iacockpit-ci conservé. Trois groupes de neuf volumes identifiés par rôles et archives, dont closure026 et deux ci025. [Inventaire](../../cycles/004/retention.json) |
| C3 | Répéter en isolation et vérifier les transitions avant fusion | K319–422. [PR 67 et 68](../../cycles/004/integration.json) SUCCESS et PASS. Arbres des têtes 4d7a68d et 488c26c égaux à ceux des intégrations d9815c4 et 8eb77e1 respectivement. Accords attestés par le coordinateur |
| C4 | Suspendre, restaurer, archiver sans perte ni doublon | T435, K403 et K411. Deux interruptions, deux rejeux par restauration sur copies. Sur cible, capture, sauvegarde et restauration de même empreinte 4f0cd960… avant archivage. main, master et review désactivés avec 0, 65 et 0 builds |
| C5 | Vérifier les trois builds, refuser la promotion du rouge et recréer le contrôleur | T525, T691. Branche #3 488c26c et master #1 8eb77e1 verts avec TEST sur 49680 et 59760. #4 22e6a14 rouge à java, sans paquet ni TEST. Contrôleur remplacé, 70 tentatives et mêmes historiques, file vide. Reçu lignes 2–67 et 144–245 |
| C6 | Protéger toute activité ou preuve unique et conditionner le retrait | T471, T500. En l’absence de conteneurs, comparaison directe aux trois archives après accord distinct. [Retrait](../../cycles/004/retirement.json) de 27 volumes exactement, aucun différé. Une simulation ne verrouille pas le retrait ultérieur |
| C7 | Vérifier topologie au repos et préservation des tiers | T415, T422, T525. [État final](../../cycles/004/final.json) et [contrôle](../../cycles/004/closing-check.json) PASS, un observateur, contrôleur local sans exécuteur et deux agents mono-exécuteurs. Aucun changement des ports, réseaux ou volumes permanents pendant le retrait. Voir réserves |

## Conception et risques

Vague 2, qa_architecture et qa_robustesse indépendants. Relectures locales de régression, sécurité défensive et performance par audit071.

- SOLID et KISS. La CLI délègue à l’inventaire, la sauvegarde et la recette. Le client de recette fournit url et query à promotion.terminal sans registre mutable. L’extension des sondes reste limitée aux signatures reconnues, avec refus des variantes altérées (ci/migration_backup.py:168–207, T113, T263–315). Pas d’abstraction spéculative identifiée au titre de YAGNI.
- DRY. La règle WAITING dans ci/migration_backup.py:110–116 concorde avec ci/deployment.py:125–155. En cas d’évolution, partager le prédicat pur éviterait une divergence. Conserver la lecture sans réconciliation des schémas 4 à 7. Un nouvel inventaire est nécessaire pour comparer les preuves avec verdict.
- La lecture SQLite transactionnelle refuse les journaux instables. La capture exige une destination neuve et vérifie l’arrêt avant et après copie (ci/migration_backup.py:27–55 et 335–361). Le test d’interruption T435 ne simule pas un dépassement de délai de docker cp après écriture partielle. Vérifier à l’avenir le refus de restaurer un tel flux.
- L’inventaire contrôle les montages et utilise des lectures sur boucle locale sans redirection, avec réponse limitée à 16 Mio et délai de 10 s (ci/migration_inventory.py:143–186 et 207–247). Deux lectures par job en sus des requêtes globales. La mémoire croît avec les tentatives et les chemins inventoriés. Suivre durée de capture, taille, file, refus et doublons.

## Diagnostics et exécutions

Vague 4, contrôles locaux depuis la racine indiquée. Java et web inchangés. Les rapports complémentaires du build qualifié sont sous `../../build/j04/{reference,combined}`. La tentative locale `python -B tools/validation_summary.py --target 8eb77e1ef95d072d574dbf57ff3028b689205c57 --policy errors-v1` avec les quatre paires --reports a rendu wait, code 2, quatre en attente, jeton `e9ab0904f45a71b937ecf6faf70bbb825c81ef2ae85ebe6539ee05748e7aafde`. Le candidat local inclut les pièces documentaires. Ce résultat ne certifie pas le combiné.

Revue ciblée sur les objets Git fournis sous `../../build/j04/objects`. Le combiné `cfe6f6581207043ad598b239f0f1bb69233ffb11` a pour parents HEAD et 488c26c. Son arbre `f6eb262e5de70d209da97a8238feed4552fff939` est identique à HEAD, git diff --exit-code 0. Empreinte commune `d7d476fb45d60fecba2ac5ca151fa21d5bb2e76622c10293e77f5070fad4a762`. Python en mémoire, tools.diagnostics.tree, prepare_pair, classify et blocks(errors-v1) sur ces deux arbres, code 0. Rapports complets, profils identiques par outil, portée all-project-sources. Zéro nouveau, aggravé, amélioré ou résolu. Les codes unitaires des commandes d’origine sont inconnus.

| Outil et méthode | Périmètre et profil abrégé | Erreurs et avertissements |
|---|---|---|
| javac 25, Gradle compileJava et compileTestJava | 97 fichiers, 408f9770 | 0 et 28 inchangés |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest, verifyModules | 97 fichiers, caafcf37 | 0 et 0 |
| TypeScript 5.9.3, npm.cmd --prefix web run check | 68 fichiers, e96ae433 | 0 et 0 |
| ESLint 10.17.0, npm.cmd --prefix web run lint | 41 fichiers, 54deb8f6 | 0 et 0 |
| Python, compile en mémoire et graphe AST des imports directs, code 0 | Six fichiers Python du diff, commentaires et tests en anglais | 0 et 0, aucun cycle repéré dans ce graphe |
| JetBrains Project_Default | Facultatif, sans export actuel | Inconnus, avertissements faibles compris |

- Le cycle 003 rapporte 91 contrôles sans échec ni omission sur copies, codes 0. 22 tests migration, un test cluster de restauration, 62 tests CI, sync et cluster, six de qualification. Portée et limites des exécutions parallèles dans le reçu 001. Ces résultats historiques précèdent la PR 68.
- `../../build/f071/migration-tests.txt`, révision 488c26c de même arbre que HEAD, code 0, 27 tests en 180,264 s. Vérification des noms des 26 méthodes actuelles de ci.test_migration, dont les quatre nouvelles, et de test_migration_archives_only_attributed_jobs. Cette pièce complète la preuve demandée par qa_couverture. Le reçu 002 atteste aussi 52 tests de python -B -m unittest ci.test_ci.MonitorTest ci.test_sync en 45,094 s, code 0. Aucun cumul des suites qui se recouvrent.
- Les contrôles de recette, repos, retrait et rapprochement final sont rapportés à 0. Les assertions Python locales confirment les arbres des PR, les trois builds, les empreintes de sauvegarde, les intervalles, l’inventaire retiré et l’empreinte du prompt 002, code 0. Le premier rapprochement demandait à tort les URL TEST dans measurements.json. Elles figurent dans receipt.json et final.json, comparés intégralement pour les builds.
- UI non applicable aux parcours du cockpit. Aucun changement de données, droits ou rendu web. Les [mesures](../../cycles/004/measurements.json) indiquent 45 cas et 13 audits par succès qualifié. Aucun parcours manuel, dimension, saisie ou navigateur revérifié. Les paquets sont ceux du reçu, sans reconstruction locale.

## Matrice non fonctionnelle et traçabilité

| Exigences | Critères et tâches | Attendu, observation et preuve |
|---|---|---|
| NFR-S-001, NFR-S-004 | C1, C4–C6, 001 et 002 | Refuser les opérations non autorisées et tracer les accords. 403 initial, contrôles T168 et T500, autorisations distinctes consignées dans 002 |
| NFR-S-002, NFR-S-006 | C1–C7, 001 et 002 | Protéger les données et les journaux. T399 et T556 contrôlent le masquage, reçus expurgés, aucune inspection des archives privées |
| NFR-R-001, NFR-R-002, NFR-R-005 | C3–C6, 001 et 002 | Reprendre sans perte de preuves ni doublon. K319–422, T435, même empreinte restaurée et compte stable à 70 |
| NFR-R-003, NFR-R-004 | C4, C6, 001 et 002 | Refuser conflit et écrasement. T435, T471 et T500, nouvelle destination et refus en cas de reprise |
| NFR-C-002, NFR-C-003, NFR-C-010 | C3, C5, C7, 001 et 002 | Cinq intervalles recalculés, pic de deux, aucun chevauchement par branche ou agent. Isolation sur copies K870–946, douze échantillons sur cible, sans observation continue |
| NFR-C-006, NFR-C-007 | C3–C6, 001 et 002 | Lier les SHA et empreintes et bloquer les preuves incomplètes. PR et combiné vérifiés, T354–375, T584–598, T691 et témoin rouge sans promotion |
| NFR-C-008, NFR-C-011 | C4–C7, 001 et 002 | Diagnostic rouge conservé après retrait dans final.json, inventaire comparé, trois groupes retirés sans résidu attribué |
| NFR-Q-001, NFR-Q-007 | C1–C7, 001 | Diagnostics et graphe ci-dessus, absence d’erreur et de nouveau cycle observé |
| NFR-Q-006, NFR-Q-009 | C3, C4, C6, 001 | Revue de conception, tests des sondes, refus des substitutions et régression J03 vérifiée. Le journal rouge initial J03 n’est plus disponible |

Les droits projets et la passerelle ne changent pas, NFR-S-003 et NFR-S-007 exclus. Les objectifs indicatifs de détection sont mesurés après reprise du lanceur (202, 397 et 573 ms), sans mesure depuis le changement Git. Durées de 441,132 s, 138,173 s et 291,503 s sous 30 minutes. Saturation non établie. Lisibilité à 80 et 120 colonnes vérifiée sur copies selon 001.

## Synthèse, réserves et gouvernance

Vague 6, avis locaux de traçabilité, gouvernance et synthèse par audit071. Le [registre](../../cycles/004/missions.json) sépare receipt071, review071 et audit071. Début de l’audit vers 16 h 24 CET, durée inférieure à dix minutes, GPT-6, PowerShell, Git, Python et iaflow. Vague 1 vers 16 h 25, vague 2 vers 16 h 27 et vague 3 vers 16 h 28. Les cinq missions v071 en contexte neuf ont duré moins de deux minutes chacune, sans écriture. Registre contrôlé avant les lots et avant verdict. En raison des places disponibles et à la demande du parent, les autres passes ont été effectuées localement selon les profils, y compris qa_statique, qa_execution et qa_nonfunctional en vague 4. Elles ne constituent pas des avis indépendants entre elles. Le parent doit relire la synthèse et les mandats. Aucune autocertification des droits effectifs ou des coûts. Vague 5 exclue. Aucun service appelé, aucune correction, publication ou boucle.

- **C7, réserve de suivi.** qa_couverture souligne que le contrôle de recréation ne compare pas chaque ressource personnelle. K403 et K411 vérifient le job tiers après les rejeux. Les [témoins](../../cycles/004/witnesses.json) gardent la même empreinte pendant la bascule et les 75 ressources tierces sont stables pendant le retrait. Entre ces deux opérations, trois conteneurs personnels préexistants se sont arrêtés lors du redémarrage de l’hôte. Le volume de base préexiste, son contenu n’a pas été vérifié. Les deux TEST ont retrouvé identité, santé et fonctionnement avec des bases vides, compatibles avec la base jetable prévue au point 5 de la spécification CI. Les pièces ne permettent pas de conclure à une conservation individuelle continue. Les contrôles ciblés du changement sont satisfaits. Pour une prochaine migration, isoler les relevés individuels des témoins des variations d’état et des TEST.
- **C4, réserve de suivi.** La variation XML du master historique reste inexpliquée. Le [suivi](../../cycles/004/suivi.md) confirme la désactivation, le même script et les mêmes 65 historiques et empreintes de journaux. Le contrat de ci/migration.py:60–62 est satisfait. Surveiller la dérive XML séparément.

## Fiches et contrôle de clôture

Les [premières fiches](../2026-12-29-122036-7700bd5/index.md) J01 et J02 et la [reprise J03](../2026-12-29-130753-7700bd5/J03.md) restent résolues dans 001, avec T113, T399, T598, T357 et T584. Les pièces de 002 lèvent la cause ci.migration.permanent-receipt-missing du [dernier audit](../2026-12-29-134502-7700bd5/index.md). [J04](../2026-12-29-134502-7700bd5/J04.md) est clôturable. Les réserves sont facultatives, sans défaut produit démontré ni contrôle obligatoire restant. Aucune fiche ouverte, aucune tâche à créer, réemployer ou exécuter. Conversion et reprise sans objet.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Depuis la racine, iaflow 0.5.2 doctor, capabilities et plan test confirment la liaison locale, 20 extensions adaptées et aucune manquante. git diff --check 8b40443 et python -B tools/workflow.py avec --story 071 puis --missions docs/stories/071/cycles/004/missions.json, codes 0. Ancienne story sans matrice structurée, revue manuelle ci-dessus. Seules écritures documentaires de l’auditeur, ajout des cinq mandats au registre et présent index. Contrôle strict du nouvel index par .agents/skills/validation-tasks-fr/scripts/controle.py --strict, ordre vide et prochain numéro libre 003. Les liens historiques vers task-002.md relèvent du suivi de clôture par le parent.

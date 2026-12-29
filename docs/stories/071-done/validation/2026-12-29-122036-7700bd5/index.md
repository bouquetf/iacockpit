# Story 071 — NO GO

La copie du contrôleur échoue avant réinjection. Le registre peut encore référencer une revue TEST absente et le retour conjoint au volume et au registre initiaux reste à prouver. Conserver les installations et suspendre 002. Les 67 régressions réussies excluent le test en échec. Aucun changement produit, aucune correction, bascule, suppression, publication ou relance.

- Cause stable : ci.migration.controller-archive-mismatch
- Cause stable : ci.migration.unverified-test-review
- Cause stable : ci.migration.incomplete-rehearsal
- Cause stable : ci.migration.permanent-receipt-missing

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [J01](J01.md) | P1 | À corriger | story_realisation | Aucun | Identifier et résoudre la divergence de configuration contrôleur |
| [J02](J02.md) | P1 | À corriger | story_realisation | Aucun | Rapprocher les pièces des revues TEST historiques |
| [J03](J03.md) | P1 | Contrôle bloqué | story_realisation | [J01](J01.md), [J02](J02.md) | Prouver la restauration conjointe, le rejeu et la qualification sur piles isolées |
| [J04](J04.md) | P1 | Contrôle bloqué | story_realisation | [J03](J03.md) | Vérifier les trois builds, la topologie et les décisions de conservation après accord |

## Périmètre et preuves

Le 29 décembre 2026 dans `.worktrees/071`, branche `story/071`. Base fournie, base commune et HEAD identiques `7700bd50af7a67611b3de50504ccb72feba6478d`. Index Git vide de changements. Comparaisons de travail à HEAD et à la base identiques. Aucun renommage ou retrait. Les quatre fichiers suivis modifiés sont le guide CI, le Dockerfile, l’initialisation Groovy et le test Cluster. Les sept ajouts hors Git comprennent les quatre modules Python de migration, leur suite, la fixture Jenkinsfile et legacy.json. Les autres ajouts concernent la préparation et le suivi de la story. Première édition, aucun ancien constat à clore.

Le [plan](../../cycles/001/plan.json) fixe errors-v1. Avant conversion, les 10 fichiers applicatifs, 5 de qualité et 7 de suivi correspondent par SHA-256 à `tmp/demande.json`. Le plan local reproduit le candidat `cac8c9b79393afc1410e304e53aa65d43fb7290d2ff6b23d958b6679c656064e` et le groupe application `79c9f4125ecd396b9e7e0aea10ea00424129b67d5f87644be339985a41610376`. L’ajout de métadonnées aux prompts modifie le suivi. Actualiser son empreinte avant toute reprise. Le candidat décrit ici précède ces annotations.

La [story](../../story.md), la [conception](../../conception.md), la [matrice](../../qualite.md), le [protocole](../../non-fonctionnel.md), la [spécification CI](../../../../specification/ci-cd-locale.md), le [plan d’implémentation](../../../plan-implementation.md) et les [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md) déterminent les oracles. Les liens des copies figées sont relatifs au dossier source. Utiliser ces liens directs. Les extraits ci-dessous résument les [preuves de 001](../../cycles/001/task-001.md), le [suivi](../../cycles/001/suivi.md) et le [relevé initial](../../cycles/001/inventaire-initial.md). Les journaux tmp sont locaux et temporaires.

## Critères et couverture

Les numéros de ligne partent de la racine du worktree. 001 porte les outils sur copie et 002 la recette réelle.

| Critère et tâches | Situation et résultat attendu | Observation et limite | Preuve |
|---|---|---|---|
| C1 · 001, 002 | Lire sans rapprocher, identifier la sonde et les scripts actifs | Fixture avec tentative en attente intacte. Trois HTTP 403 anonymes sur site, versions, jobs, files, observateurs et preuves réels inconnus | ci/migration.py:33-51, ci/test_migration.py:108-121, relevé |
| C2 · 001, 002 | Comparer provenance, montages et témoins avant classement | Simulation sur deux groupes et un étranger. Sur site, iacockpit-ci à conserver, closure026, ci025-e502… et volumes ci025-83e5… à examiner. Aucune attribution de retrait certaine | ci/migration_inventory.py:141-184, ci/test_migration.py:91-130, relevé |
| C3 · 001, 002 | Répéter sur copie indépendante puis qualifier le SHA publié par un Jenkins de confiance | Deux recréations franchies. Restauration bloquée. Deux qualifications modélisées en mémoire, essai conjoint sur piles jetables absent. Aucune PR ni validation de SHA publié dans cet audit | ci/test_cluster.py:230-281, ci/test_migration.py:91-96, ci/README.md:24-70 |
| C4 · 001, 002 | Suspendre, sauvegarder et restaurer le registre et le volume initiaux, archiver main/master/review, garder le job étranger et un observateur à la reprise | Échec Changed pipeline. Le test capture après les deux bascules et conserve le registre en place. Le rejeu synthétique ne couvre pas la restauration conjointe. Revue TEST manquante acceptée par history | ci/test_cluster.py:256-302, ci/test_migration.py:240-271, ci/migration_backup.py:81-90,172 |
| C5 · 001, 002 | Relire les trois builds, leurs preuves et TEST, exclure la promotion du rouge, recréer sans doublon | 42/43/44 fictifs avec Runtime simulé. Aucun reçu réel de branche verte, branche rouge ou master intégré, aucun redémarrage permanent vérifié | ci/migration_receipt.py:31-145, ci/test_migration.py:412-465 |
| C6 · 001, 002 | Restaurer après interruption, conserver en cas d’activité, de preuve manquante ou de doute, obtenir accord distinct | Refus simulés de reprise et archive absente. La lecture des revues historiques manque. Aucun retrait autorisé. Conserver les trois groupes à examiner | ci/migration.py:82-108,157-161, ci/test_migration.py:302-325 |
| C7 · 001, 002 | Comparer avant/après, un projet CI permanent, contrôleur local à zéro exécuteur et deux agents à un chacun | Trois contrôleurs actifs observés, ports 18080, 18126 et 58474. Inventaire final, isolation après bascule, observateur et absence de résidus non démontrés | ci/migration.py:54-79,153-156, ci/migration_receipt.py:18-30, relevé |

Le [guide CI](../../../../../ci/README.md) couvre le diagnostic, la sauvegarde, la reprise et le retrait ciblé. L’exécution de bout en bout reste à prouver. Une simulation ne donne aucun droit de retrait.

## Exigences non fonctionnelles

| Identifiant | Critère et tâche | Attendu | Observation sur le candidat et preuve |
|---|---|---|---|
| NFR-S-001 | C1, C4 · 001/002 | Lectures autorisées et refus sans mutation | GET local après contrôle de topologie, rejet synthétique avant appel, trois refus anonymes. Lecture autorisée permanente à établir (ci/migration_inventory.py:196-214, ci/test_migration.py:119-130) |
| NFR-S-002 | C1, C5 · 001 | Écarter les secrets des traces | Marqueur fictif absent du succès et de l’erreur simulée, contrôle local décrit ci-dessous. Exports privés à tenir hors dépôt |
| NFR-S-004 | C4-C6 · 001/002 | Relier opération, identité et résultat | Reçus synthétiques, aucune trace de bascule permanente, revues historiques non relues (ci/migration_backup.py:90) |
| NFR-S-006 | C3 · 001 | Données synthétiques, isolation | Projet jetable et IPAM dédié dans le suivi, arrêt et retrait visibles dans cluster071-restore.log. La paire de qualifications manque |
| NFR-R-001 | C4 · 001 | Cohérence après interruption | Restauration réelle sur copie bloquée avant réinjection, ci/test_cluster.py:281 |
| NFR-R-002 | C4-C5 · 001/002 | Deux rejeux sans nouvelle admission | Rejeu synthétique ci/test_migration.py:257-268. Assertion sur volume neuf non atteinte |
| NFR-R-003 | C6 · 001 | Refuser écrasement et activité concurrente | Destination existante et observateur revenu refusés, ci/test_migration.py:267-268,309-312 |
| NFR-R-004 | C4 · 001 | Comprendre l’arrêt et reprendre | Sortie contrôlée 2 avec consigne de préservation, champ en désaccord non identifié, reprise à démontrer |
| NFR-R-005 | C4, C6 · 001 | Restaurer les deux états interrompus | Archive du seul état après bascule, ci/test_cluster.py:273-281. Couverture insuffisante |
| NFR-C-002 | C5 · 002 | Une exécution active par branche | Intervalles post-bascule absents. ci/test_ci.py:698 vérifie le rejet de chevauchement en test |
| NFR-C-003 | C5, C7 · 002 | Pic de deux exécutions au plus | Deux agents attendus par permanent(), pic post-bascule non mesuré |
| NFR-C-006 | C3, C5 · 001/002 | SHA, parents, job, build et empreintes exacts | Contrôle simulé ci/test_migration.py:445-465. Aucun triplet réel |
| NFR-C-007 | C5-C6 · 001/002 | Bloquer en cas de preuve incohérente | Refus simulé du rouge déployé. Intégrité de la sauvegarde des revues incomplète. Aucune promotion réelle déduite |
| NFR-C-008 | C4, C6 · 001 | Relire hors ligne après échec | quick.json altéré rejeté sur fixture, ci/test_migration.py:269-271. Historique complet sur volume restauré non relu |
| NFR-C-010 | C3, C7 · 001/002 | Aucune ressource partagée entre exécutions indépendantes | Contrôle de topologie en code, preuve croisée des deux piles et mesure post-bascule manquantes |
| NFR-C-011 | C6-C7 · 001/002 | Comparer les résidus après nettoyage autorisé | Retraits de la pile du test en échec visibles, aucun inventaire final permanent. Les volumes incertains restent protégés |

Recommandations C1, C4, C5 et C9 de la spécification CI distinctes des critères de la story. Détection sous 60 s, 30 min avec reprises, 4 CPU, 8 Gio, 10 Gio et lisibilité à 80/120 colonnes non mesurées ici. Aucun blocage ajouté pour ces objectifs. S3 et S7 concernent les droits multi-projets et la passerelle inchangés. C12 et C13 exclus par la spécification. S5 exploratoire, aucun changement de versions de plugins.

## Revues

Vagues 1 à 4 en passes locales distinctes de v1 faute de place pour tous les rôles. Périmètre et métier, régression, architecture, robustesse, sécurité défensive, performance, couverture, statique, exécution sur preuves et exigences non fonctionnelles. Les substitutions ne valent pas autant de revues indépendantes. Vague 5 exclue en audit.

- Régression et robustesse. La désactivation générale devient conditionnelle à la provenance des jobs racine (ci/jenkins/init.groovy:162-199). Une collision non attribuée doit arrêter l’installation. Une différence d’archive bloque la suite. Distinguer une sérialisation différente d’une configuration réellement modifiée avant tout correctif.
- SOLID. Inventaire, copie et recette sont séparés. Les modes historiques s’étendent par legacy.json. Les doubles de Controller fournissent les dictionnaires attendus mais ne reproduisent pas les écarts entre GET et tar. Les consommateurs quiet et permanent ont des attentes distinctes. Les décisions accèdent à des données explicites, la lecture des fichiers de revue reste confinée à la recette, ce qui laisse un manque à la sauvegarde.
- DRY. Le rendu de référence Python (ci/migration_inventory.py:46) et celui de Groovy (ci/jenkins/init.groovy:156) doivent rester concordants. Vérifier les valeurs de confiance sur Jenkins jetable. Réutiliser la vérification de ci/review.py:143 pour les preuves historiques.
- KISS et YAGNI. Commandes explicites, simulation sans suppression, copie vers répertoire neuf. Aucun mécanisme supplémentaire de retrait automatique requis. L’erreur générique de comparaison demande un diagnostic expurgé du champ.
- Sécurité et performance. Pas de nouvelle dépendance. Inspection via GET local, registre SQLite en lecture seule et sorties limitées. Pour J jobs, inventaire de contrôleur en 3 + 2J requêtes, 16 Mio par réponse maximum (ci/migration_inventory.py:196-242). Estimation, sans mesure de charge. Surveiller durée, volume copié, file, doublons et écarts de preuves.
- UI non applicable. Aucun écran, état visible, droit ou contrat du cockpit touché. Navigation, clavier, navigateur, dimensions et axe sans objet. Les preuves navigateur de qualification d’un paquet restent attachées à ce paquet.

## Diagnostics et commandes

Commandes à la racine de 071 sur le candidat ci-dessus. V1 n’a lancé aucun service. Les essais de piles sont ceux du coordinateur, sur Compose dérivé avec IPAM explicite après épuisement des réseaux automatiques. Cette première erreur d’infrastructure est distincte du refus applicatif.

| Outil, version ou profil | Commande ou méthode et périmètre | Code | Erreurs / avertissements | Preuve et portée |
|---|---|---|---|---|
| iaflow 0.5.2 | doctor, capabilities, plan test | non relevés individuellement | 0 extension manquante / 20 modifiées | Liaison validation-workflow-fr active |
| Git 2.45.1.windows.1 | git diff --check | 0 | 0 / 0 | Lignes suivies, aucun écart |
| Python 3.13.7 | python -B - avec compile et warnings, AST et graphlib sur les 6 fichiers Python, contrôle de fins de lignes sur 11 chemins ci | 0 | 0 / 0 | Aucun cycle direct trouvé entre les modules contrôlés. Code, commentaires et tests en anglais. Guide en français |
| Git et Python | git show des Jenkinsfile bec5aea, 30a3297 et 04eb99b, rendu par nom et mode avec délai 1800 et pause 0 | 0 | 0 / inconnu | 15 empreintes sur 15 identiques à legacy.json |
| Python 3.13.7 | python -B tools/validation_plan.py tmp/demande.json et vérification des empreintes | 0 | 0 / inconnu | Instantané initial vérifié, aucune preuve d’exécution déduite du plan |
| Python 3.13.7 | python -B tools/workflow.py --missions sur les deux registres et --story 071 | 0 | 0 / signalement de story sans correspondance NFR structurée | 26 skills, 40 profils, vérification NFR manuelle ci-dessus |
| CLI Python | python -B -m ci.migration --help, ControllerTests.test_controller_output_redacts_an_unknown_job et main avec run simulé levant ValueError contenant le marqueur fictif | 0 | 0 / inconnu | Un test réussi et erreur contrôlée 2 sans marqueur |
| Python sur données fictives | Appeler history sur un dossier inexistant avec tentative 027 terminée, revue QUEUED et empreinte de 64 caractères. Comparer pipeline sur job_xml('main') avec et sans LF final | 0 | deux observations / inconnu | Entrée approvals produite sans fichier. Champs parsés identiques, SHA brut différent. Le journal réel ne précise pas le champ divergent |
| Python 3.13.7, incrément | python -B -m unittest ci.test_migration ci.test_ci.MonitorTest ci.test_sync | succès déclaré | 0 / inconnu | 66 en 39,468 s selon reçu, sans journal brut. 14 migrations confirmées par q2, décomptes non additionnés |
| Cluster jetable | ci.test_cluster.ClusterTests.test_migration_archives_only_attributed_jobs | 1 | 1 / inconnu | 1 test en 39,122 s, tmp/cluster071-restore.log. L’ancien succès dans tmp/cluster071-ipam.log est périmé |
| Régressions sur piles jetables | Suite Python pilotée par le coordinateur, ci.test_ci, ci.test_sync, six tests historiques Cluster et ci.test_qualification.QualificationFixtureTests | 0 | 0 / inconnu | 67 réussis en 570,064 s, aucun ignoré, tmp/071-regression.log |
| Qualification intégrale | ci.test_qualification.QualificationTests.test_branch_then_squashed_master | inconnu | inconnu / inconnu | Absente du journal des 67. À fournir pour J03 selon la matrice |
| JetBrains Project_Default | Inspection non produite | inconnu | inconnu / inconnu, faibles compris | Recommandée sous errors-v1, hors blocages |

NFR-Q-001 et NFR-Q-007 · C1-C7, 001. Diagnostic Python et graphe local ci-dessus. Aucun nouveau consommateur Java ou web, aucun changement de classe, client ou configuration de leur build. Gradle, Checkstyle, npm, ESLint et comparaison de leurs rapports hors de cette cible CI. Java vérifié avec java -version, Temurin 25.0.5.1. Le build complet du SHA publié appartient à la transition et reste à prouver. NFR-Q-006 · revue de conception ci-dessus. NFR-Q-009 · exiger pour 001 les cas négatifs J01 à J03 avant clôture. Les avertissements ne suffisent pas à bloquer sous errors-v1.

## Synthèse et gouvernance

Vague 6, passes de synthèse et planification locales distinctes par v1 selon les profils qa_synthese et qa_planification. Les avis indépendants suivants ont été transmis par le coordinateur et ses agents sur [registre](../../cycles/001/missions.json).

- qa_trace t1 recommande NO GO. Premier cycle, aucune édition antérieure. La preuve IPAM précède l’enrichissement. Les preuves de restauration, revues TEST et recette sont insuffisantes. Les régressions étaient en cours lors de l’avis. Leur résultat terminal ci-dessus complète la matrice sans lever ces écarts.
- qa_governance g1 recommande NO GO. Auteurs a1/a2 distincts de r1/r2 et q1/q2. Deux registres conformes, changements sous ci pour le produit. Aucune exposition ni violation avérée dans les pièces examinées. Attribution individuelle de la reprise, frais et durées non vérifiables. Reprise unique consommée. Arbitrage humain avant toute nouvelle correction.
- NFR-W-001 à NFR-W-005, NFR-W-007 et NFR-W-008 · périmètre justifié, critères et tâches rapprochés, preuves réutilisées selon leur portée. Aucune nouvelle exigence imposée. Suite complète encore ouverte. NFR-W-009 sans défaut antérieur hors périmètre établi. Aucun autre cycle engagé.

## Conversion et état final

Les contrôles après essais du [relevé](../../cycles/001/inventaire-initial.md) retrouvent les quatre groupes aux mêmes effectifs, trois contrôleurs et six agents actifs. Aucun nom de conteneur, réseau, volume ou dépôt d’image des treize projets jetables ne subsiste. Cela ne démontre ni l’intégrité des données privées ni l’état final attendu après migration.

Le premier contrôle proposait 003 pour quatre constats sans balise. Les deux prompts ouverts couvrent déjà leurs causes. Aucune création et aucune clôture. Les copies d’origine conformes au plan sont archivées hors suivi dans tmp/071-audit-prompts-2026-12-29-122036-7700bd5. Les rubriques, identifiants, oracles et liens ajoutés conservent les directives existantes. Aucun contrat HTTP créé.

| Constats | Tâche réemployée | Dépendance et état |
|---|---|---|
| J01, J02, J03 | 001 | J01 et J02 avant J03. Première disponible dans le graphe, reprise soumise à arbitrage |
| J04 | 002 | Après 001 et accord de bascule. Retrait sous accord supplémentaire |

Les deux tâches conservent story_realisation et story_relecture, profils distincts reconnus par le plan. Un seul auteur à la fois. Contrôles de conversion à la racine, code 0 pour chacun.

- python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/071/validation/2026-12-29-122036-7700bd5/index.md --strict
- python -B tools/workflow.py --story 071 (correspondance NFR manuelle)
- python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 071 (ordre 001, 002, seule 001 disponible)

Reprise éventuelle après décision explicite et vérification des prérequis, jamais lancée par cet audit.

```text
$validation-workflow-fr story 071 base 7700bd50af7a67611b3de50504ccb72feba6478d avec corrections fiche docs/stories/071/validation/2026-12-29-122036-7700bd5/J01.md
```

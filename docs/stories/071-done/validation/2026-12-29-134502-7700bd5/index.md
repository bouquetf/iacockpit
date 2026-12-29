# Story 071 - NO GO

Audit du 29 décembre 2026 à 13 h 45. **La recette permanente manque.** La tâche 001 est terminée sur copies isolées. Les 91 contrôles réussis ne qualifient pas le SHA publié de 071. Conserver les installations et suspendre 002 jusqu'aux preuves et décisions humaines de [J04](J04.md).

- Cause stable : ci.migration.permanent-receipt-missing
- Blocage externe : oui

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [J04](J04.md) | P1 | Contrôle bloqué | story_realisation | 001 terminée, accords externes attendus | Prouver la recette réelle et la conservation des historiques avant tout retrait |

## Cible et périmètre

Vague 1, qa_perimetre et qa_metier. Audit de la [story entière](../../story.md) dans `.worktrees/071`, branche story/071. Base, base commune et HEAD `7700bd50af7a67611b3de50504ccb72feba6478d`. Candidat local `97635c0c87c4a6db9ae016c2e985d76f8fa93de1d0f2363598610b59dc23d24e`. [Plan errors-v1](../../cycles/003/plan.json), [conception](../../conception.md), [matrice](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md) et [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md).

`git status --short --untracked-files=all`, `git diff --cached` vide et `git diff HEAD`. Modifications de ci/README.md, ci/jenkins/Dockerfile, ci/jenkins/init.groovy et ci/test_cluster.py. Sept ajouts non suivis dans ci, quatre modules migration, test_migration.py, fixtures/metadata.Jenkinsfile et jenkins/legacy.json. Le reste relève de la story, préparation, tâches, cycles et validations. Aucun changement étranger repéré. Depuis le [deuxième audit](../2026-12-29-130753-7700bd5/index.md), a1 a touché le guide, migration_backup.py et test_migration.py selon le [suivi](../../cycles/003/suivi.md).

## Critères et couverture

Vagues 1 et 3, qa_metier et qa_couverture. Tâche 001 sur copies, [reçu et commandes](../../cycles/003/task-001.md). Tâche 002 sur site, [suspension](../../cycles/003/task-002.md). T désigne ci/test_migration.py et K ci/test_cluster.py, suivis des lignes. Les observations sur site se limitent au [relevé initial](../../cycles/001/inventaire-initial.md) et au relevé terminal de 001.

| Critère | Action et résultat attendu | Preuves et limites |
|---|---|---|
| C1 | Lire sans rapprocher la file, comparer les scripts et détecter les sondes | ci/migration.py:33-51, T138-152 et K230-277. Tentative préservée et métadonnées reconnues. Trois HTTP 403 anonymes, inventaire logique réel incomplet |
| C2 | Attribuer par provenance, protéger l'activité et les tiers | ci/migration_inventory.py:143-187, T153-169 et K230-277. Deux qualifications successives dont une active. Conserver iacockpit-ci, examiner closure026, ci025-e502… et les neuf volumes ci025-83e5… sans présumer leur propriété |
| C3 | Répéter en isolation puis prouver le SHA publié via un Jenkins qualifié | K319-422 réussi. Qualification synthétique de HEAD. Preuve de transition et accord de fusion absents |
| C4 | Suspendre, restaurer registre et volume, archiver main, master et review sans toucher aux autres jobs | K319-422 et T320-384. Deux restaurations et deux rejeux par restauration, files, autorisations, historiques et témoin comparés. Observateurs simulés sur les qualifications. Sur site distinguer restauration fidèle et archivage selon J04 |
| C5 | Vérifier trois builds, deux TEST, le refus du rouge et la recréation sans doublon | ci/migration_receipt.py:35-134, T410-439 et T576 et suivantes sur données fictives. Reçus et URL de la cible absents |
| C6 | Suspendre sur reprise d'activité ou perte de preuve et restaurer sans retrait indu | T230-258, T320-409 et T469-532. Refus avant copie et simulation, interruption légitime conservée. Aucun retrait autorisé |
| C7 | Comparer au repos projets, réseaux, ports, volumes et exécuteurs | ci/migration_receipt.py:20-33 et T410-439. Trois contrôleurs et six agents initialement, groupes retrouvés en fin de cycle, plus la qualification distincte de 039. Unicité permanente non établie |

Le [guide CI](../../../../../ci/README.md) lignes 24-75 décrit le diagnostic, le retour arrière, la bascule et les retraits conditionnels. Sa ligne 48 doit être interprétée selon la phase. La comparaison de migration exige les anciens jobs désactivés et ne valide donc pas à elle seule une restauration antérieure à la bascule.

## Conception et régression

Vague 2, qa_architecture, qa_regression, qa_robustesse, qa_securite et qa_performance. NFR-Q-006, C1 à C7, 001.

- SOLID. L'interface de commande sépare inventaire, sauvegarde et recette. Les contrôles de contenu sont réutilisables hors ligne, l'accès Docker dépend de deployment_runtime. Les doublures de contrôleur et d'observateur limitent la preuve sur les processus réels.
- DRY. ci/migration_backup.py:94-104 et 211-242 centralise le rapprochement du dernier passage vérifié avec SUCCESS. ci/migration.py:82-96 le réutilise. La recette vérifie en plus étapes et déploiements.
- KISS et YAGNI. La simulation ne supprime rien. Le marquage exact des sondes évite de déduire la nature d'un build de la seule configuration courante. Aucun besoin d'une nouvelle couche. Refaire l'inventaire avant export, le nouveau champ verdict empêche l'égalité stricte avec les anciens relevés. Garder les originaux.
- Robustesse et confidentialité. Registre ouvert en lecture seule, nouvelle destination exigée, contrôle des liens et empreintes avant et après copie, messages de refus bornés. Les contrôles de topologie précèdent les lectures authentifiées. Un journal déjà altéré avant la mesure initiale reste une limite.
- Coût estimé. tree_hash relit les fichiers et stocke une entrée par chemin. L'inventaire effectue deux lectures HTTP par job en plus des appels globaux. Surveiller durée de capture, taille, files, refus, dérive des empreintes et admissions doubles. Pas de mesure permanente.

### Rapprochement des éditions

[J01](../2026-12-29-122036-7700bd5/J01.md) et [J02](../2026-12-29-122036-7700bd5/J02.md) confirmés corrigés sur copies par K319-422, T284-299 et T483-532. Les contrôles acceptent le XML équivalent et refusent les changements réels et les revues TEST absentes ou substituées.

[J03](../2026-12-29-130753-7700bd5/J03.md) résolu sur copies. Cinq échecs initiaux rapportés par a1, code 1, journal initial indisponible. Le contrôle final exige PASS pour le succès 027 hors sonde. T230-258 et T469-498 refusent en sauvegarde et simulation l'interruption seule ou la combinaison bloquée malgré PASS source. Ils préservent échecs légitimes, sondes identifiées et succès complets. r1 et q1 distincts. [J04 antérieur](../2026-12-29-130753-7700bd5/J04.md) persiste pour la troisième édition.

## Diagnostics et exécutions

Vague 4, qa_statique, qa_execution et qa_nonfunctional. Windows, racine ci-dessus, Python 3.13.7 et JDK 25 selon le reçu. Sous errors-v1, aucun nouveau diagnostic bloquant établi sur le périmètre local. Pas de comparaison statique publiée du SHA de transition. Les sélections exactes et empreintes figurent au reçu 001. v2 a vérifié par Get-FileHash les quatre SHA-256 et les fins OK. Aucun service ni suite relancés pendant l'audit.

| Outil, méthode et périmètre | Code et résultats | Preuve et portée |
|---|---|---|
| Python, compilation en mémoire par q1 des six modules et tests modifiés | 0, aucune erreur rapportée, avertissements inconnus | Candidat local. Imports migration vers sauvegarde et recette puis inventaire, aucun cycle repéré par lecture. Code, commentaires et tests en anglais |
| Git 2.45.1.windows.1, git diff --check | 0, zéro erreur, un avis LF vers CRLF | ci/test_cluster.py, fichiers suivis |
| iaflow 0.5.2, doctor, capabilities et plan test | Liaison active, 20 extensions adaptées, aucune manquante | Aucune installation. JetBrains Project_Default, Ruff et Pyright sans rapport, codes et compteurs y compris faibles inconnus. IDE recommandé. Aucun consommateur Java, API ou web modifié justifiant Gradle, Checkstyle ou ESLint locaux |
| python -B -m unittest -v ci.test_migration | 0, 22 en 16,997 s par q1 après correction | tmp/q1-cycle3.log, séparateurs PowerShell RemoteException, résumé OK. Exécution auteur également verte, non cumulée |
| python -B ../../tmp/lot071-058-039/cluster.py et K319 | 0, 1 en 193,223 s après correction | tmp/restore-cycle003.log, double restauration |
| Même lanceur, ci.test_ci, ci.test_sync et six autres tests Cluster | 0, 62 en 629,021 s | tmp/071-regression3.log, en parallèle de la correction hors fichiers touchés selon reçu |
| python -B -m unittest -v ci.test_qualification | 0, 6 en 1 528,509 s | tmp/qual-cycle003.log, HEAD synthétique, en parallèle hors correctif |

Aucun échec ni omission dans les quatre résumés finaux. La qualification ne couvre pas le correctif J03. Dans build/070/qualification-bf9f90a8c57a43dd8e1de7bb45e15fa2, t2 a lu sept statuts, le parent confirme quatre PASS et un FAIL source, un PASS et un BLOCKED combinés. Échec Java et conflit attendus. Aucun recalcul des paquets par v2.

UI. Aucun parcours du cockpit, donnée visible ou droit web modifié. qa_navigation et qa_accessibilite non applicables. Suite de qualification synthétique selon reçu, trois passages de 45 cas et 13 contrôles axe chacun, sans violation, trace manquante ni contrôle incomplet. Aucune revue autonome des dimensions, navigateurs ou modes de saisie.

## Matrice non fonctionnelle

Pour chaque ligne 001 couvre les copies et 002 la confirmation réelle encore bloquée. Les contrôles Q concernent la réalisation 001. Les références K et T renvoient à la même révision que les critères.

| Exigences | Critères | Attendu, observation et preuve |
|---|---|---|
| NFR-S-001, NFR-S-004 | C1, C4-C6 | Autoriser, refuser sans mutation et tracer. K701 et K870, T230-258, autorisations restaurées et historique comparé. Droits sur site inconnus |
| NFR-S-002, NFR-S-006 | C1-C7 | Masquer les identifiants et isoler les données. T284 et T441, marqueur et job étranger masqués, réseaux synthétiques réservés. Aucun contrôle exhaustif des journaux réels |
| NFR-R-001, NFR-R-002, NFR-R-005 | C3-C6 | Interrompre, reprendre et rejouer sans doublon. K319-422 et T320-355, deux retours vérifiés avec intégrité des historiques |
| NFR-R-003, NFR-R-004 | C4, C6 | Refuser conflit et écrasement, expliciter la reprise. T320-409, destination existante et activité refusées. Concurrence réelle non vérifiée |
| NFR-C-002, NFR-C-003, NFR-C-010 | C3, C5, C7 | Une exécution par branche, deux globales, sans accès croisé. K163 et K870-946, réseaux contrôlés et pic de deux. Intervalles, pic et isolation sur site manquants |
| NFR-C-006, NFR-C-007 | C3-C6 | Lier SHA, parents, job, build et empreintes, refuser les preuves incohérentes. T469-532 et T576 et suivantes. Aucune promotion réelle déduite |
| NFR-C-008, NFR-C-011 | C4-C7 | Relire les diagnostics après échec et comparer les ressources. T320 et T483, relevé terminal sans groupe supplémentaire attribué à 071. Absence globale de résidus non établie |
| NFR-Q-001, NFR-Q-007 | C1-C7 | Compilation et frontières contrôlées selon tableau, sans comparaison globale publiée |
| NFR-Q-006, NFR-Q-009 | C3, C4, C6 | Revue de conception ci-dessus et régression J03 reproduite selon a1 puis verte selon q1 |

NFR-S-003 et NFR-S-007 hors périmètre, aucun changement des droits projets ni de la passerelle. Objectifs recommandés de détection sous 60 s, durée de 30 min et ressources non mesurés ici. Lecture à 80 et 120 colonnes vérifiée sur copies T320 et T483.

## Synthèse et gouvernance

Vague 5 exclue en audit. Vague 6 sur [registre](../../cycles/003/missions.json). Faute de places, v2 a effectué les passes distinctes des vagues 1 à 4, qa_synthese et qa_planification dans le même contexte. Elles ne constituent pas des avis indépendants entre elles. Le parent a mandaté séparément les deux avis suivants.

- qa_trace t2 confirme J03 sur copies et recommande NO GO pour la story. Candidat reproduit, 22 entrées et trois dépendances conformes en tenant compte du renommage de 001 à contenu inchangé. Ancien chemin dans tmp/demande.json périmé. Preuves externes d'exécution, inspection et publication manquantes au plan, frozen et final_ready faux.
- qa_governance g2 recommande NO GO. Registre valide, seul a1 mandaté en écriture produit, r1 et q1 distincts. Reprise ciblée autorisée après pause du cycle 002 selon suivi. Aucun dépassement établi. Horaires complétés par le parent. Accord original, durée et diff par mission, contrôles avant lancement, isolation et coûts non vérifiés indépendamment.
- Décision v2. Les preuves synthétiques satisfont la reprise ciblée. Le SHA publié et la migration effective restent sans recette. Maintenir la suspension, sans correction ni boucle.

## Conversion et vérifications

J01, J02 et J03 correspondent à 001 terminée. J04 réutilise la [tâche 002](../../story/task-002-done.md), seule ouverte et première dans le graphe après 001. Elle reste suspendue. Priorité P1, story_realisation puis story_relecture, profils présents. Empreintes des deux prompts conformes au plan. Aucun nouveau prompt, aucune modification de tâche ni exemple HTTP requis. La commande `python -B -m ci.migration --help` confirme les sous-commandes, code 0.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/071/validation/2026-12-29-134502-7700bd5/index.md` puis avec `--strict`, codes 0, J04 vers 002, numéro libre 003. `python -B tools/workflow.py --story 071` et `python -B tools/workflow.py --missions docs/stories/071/cycles/003/missions.json` réussissent, codes 0, 26 skills et 40 profils. La story sans correspondance NFR structurée exige la revue manuelle ci-dessus. Seuls index.md et J04.md de cette édition sont ajoutés par v2.

Reprise éventuelle après levée des prérequis, accord explicite et vérification de la révision. Aucune exécution ici.

```text
$validation-workflow-fr story 071 base 7700bd50af7a67611b3de50504ccb72feba6478d avec corrections fiche docs/stories/071/validation/2026-12-29-134502-7700bd5/J04.md
```

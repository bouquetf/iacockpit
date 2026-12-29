# Story 063 — GO avec réserves

Audit intégral UI du 28 décembre 2026 à 02 h 45 (Paris). Les six critères de [la story](../../story.md) sont vérifiés sur le candidat local. Les trois contrôles bloqués au [cycle précédent](../2026-12-28-0157-0178e43/index.md) disposent désormais de preuves. Aucun défaut confirmé ni contrôle obligatoire en attente. Cette décision porte sur le travail local et ne vaut pas promotion.

## Cible et méthode

Racine ., branche story/063. HEAD et base commune avec master 0178e4379410b3e75679900dbd180ee581db6d3c, arbre 47b2b4482d769a4685f443a773e0b96d297a9cc2. Index Git vide. État détaillé initial de 91 entrées. Le diff suivi couvre 11 fichiers CI, 645 ajouts et 25 suppressions. Le broker, isolation et python_checks alimentent Jenkinsfile et les images Jenkins et runner avec prepare.py, step.sh et verify.gradle. test_build et test_cluster exercent ces chemins. Six fichiers CI nouveaux inclus dans la revue, report.py, test_report.py, reports.groovy, report_test.groovy, Coverage.java et collect.cjs. Les autres entrées documentent la story, sa préparation, les tâches 001 à 009 terminées, les cycles et validations. Aucun changement étranger identifié.

[Conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [exigences sources](../../../../specification/exigences-non-fonctionnelles.md), [plan](../../cycles/004/plan.json) et [suivi](../../cycles/004/suivi.md). Le workflow signale une story ancienne. Rapprochement manuel des 25 exigences du protocole et des obligations de méthode. Qualification documentaire de 58 liens dans build/suite4/qualification/checks.json, revue avec documentation.md avant renommage des consignes.

Les chemins de preuve abrégés partent de build/suite4. Les SHA-256 recalculés des 17 fichiers CI et 13 entrées qualité concordent avec inputs.json après normalisation des noms de tâches terminées. Candidat 8aef95eb76f1dc9d7b2eb423dd1d2817a5ca62268ae47812f39d2eefbb98ce05, image runner sha256:24fc6f7c8154f2fc7f44ff9e7167df37e8471cf800e2364accc9ebe866515db5. reserve.json donne action=start, révision 15, frozen et final_ready vrais. Le champ full est faux dans la réservation. L'exécution est établie séparément par runner.log et full/results.jsonl avec vérification des entrées avant et après. Les SHA des dépôts Jenkins synthétiques désignent les données de test.

## Critères et couverture

Les tâches 001 et 005 couvrent le parcours commun et 009 la qualification finale. M désigne test_real_cluster, I test_cancelled_between_stages et H test_build_checks_history.

| Critère | Attendu et risque | Observation et preuve |
|---|---|---|
| C1 | Identifier branche, tentative, relance et SHA, distinguer les métadonnées | M et H, historique et mention d'absence de tests, relance reliée à l'origine. ci/test_cluster.py:108-130, ci/test_build.py:501-511,549-550,722 et rendu du SHA testé dans ci/jenkins/reports.groovy |
| C2 | Conserver ordre, commande expurgée, durée, motif et origine après interruption ou réemploi | 003, I constate quick PASS et Java bloqué avant lancement puis reprise réussie. H identifie la réutilisation fast-forward. ci/test_build.py:557,683-730. Interruption en cours couverte par le modèle Groovy |
| C3 | Conserver les échecs sans doublon avec totaux, durées et diagnostics expurgés | 002 et 004, ci/test_report.py:38-125,197-316 sur erreurs, ignorés, documents concurrents, Python et E2E synthétiques. H retrouve le test Java et AssertionFailedError après nettoyage, ci/test_build.py:535-563 |
| C4 | Distinguer zéro, absence et variation comparable | 006, H affiche les couvertures, référence #1 puis exclusions de branche et profil, ci/test_build.py:544-557. Mesures de durée, échecs, avertissements et écarts vérifiées sur le modèle et rendu, ci/jenkins/report_test.groovy:43-48,164-171. Le test Jenkins ne recalcule pas les écarts |
| C5 | Préserver le rapport partiel, isoler les tentatives et limiter la consultation | 007 et 008, I et H. Refus anonymes et croisés, absence de témoin et de balises actives, diagnostic indisponible après expiration avec synthèse conservée. ci/test_build.py:475-519,565-591, ci/test_cluster.py:123-129 |
| C6 | Préserver la décision #027 sans cockpit ni SonarQube | H vérifie PASS et FAIL, y compris après expiration. ci/test_report.py:335 contrôle la publication impossible sans modification du manifeste. Le suivi après intégration relève de #059 |

## Conception et régression

**SOLID**. Le runner mesure, ci/report.py agrège, CheckSummary choisit les données et CheckPage rend la vue. La projection dépend du manifeste existant. PythonProof conserve le contrat de dictionnaire sérialisable et garde les diagnostics séparés. Le rappel de démarrage optionnel préserve les consommateurs existants. Aucun contrat REST, client généré, schéma ou module applicatif modifié.

**DRY**. retain_worst centralise la priorité des cas JUnit. Vérifier la concordance du plan dans Jenkinsfile et CheckSummary.STAGES si une étape est ajoutée. **KISS**. En absence de confirmation de démarrage, le rapport reste prudent avec UNKNOWN. L'arrivée simultanée du marqueur et de la projection entre les lectures de ci/jenkins/Jenkinsfile:72-92 n'a pas été reproduite. **YAGNI**. La synthèse repose sur le build et ses archives sans nouveau service.

Collecte bornée à 512 documents et 8 Mio pour les entrées de tests, 96 Mio pour V8 et tas Node de 256 Mio. JaCoCo 0.8.13 fixé par empreintes. La couverture se limite aux sondes des classes de production chargées et aux fonctions des sources web chargées. Le coût de recherche d'une référence augmente avec le nombre de builds à parcourir. Surveiller les durées de collecte, les rapports incomplets et les mesures absentes. Aucun seuil de charge imposé. Anglais conforme sur code, tests et commentaires examinés.

## Exécution et diagnostics

Preuves existantes de la racine Windows x64, Python 3.13.7, JDK 25.0.5.1, Gradle 9.9.4 et Node 24.22.1. Une suite réservée par le parent puis lancée par execution634 de 02 h 24 min 19 à 02 h 39 min 52. 11 sorties à zéro, 44 tests Python sans omission. Aucune suite ni service relancés pendant l'audit. Arguments complets et durées dans full/results.jsonl.

| Commande ou groupe | Résultat et durée en secondes | Preuve sous full |
|---|---|---|
| python -B tools/workflow.py --story 063 puis --missions sur le registre, git diff --check, node --check ci/runner/collect.cjs | 0 chacun, 0,576 / 0,326 / 0,093 / 0,093 | control0.log à control3.log |
| python -B -m unittest discover -s ci -t . -p "test*report*.py" | 0, 18 tests, 1,959 | control4.log |
| groovy.ui.GroovyMain ci/jenkins/report_test.groovy | 0, modèle, HTML et interruption, 4,629 | control5.log |
| unittest ciblé build et cluster puis python -B build/suite4/runtime.py | 0 chacun, 19 tests et rendu de comparaison, 0,761 / 5,802 | control6.log et control7.log |
| python -B -m unittest ci.test_python_checks | 0, 4 tests, 0,798 | python_checks.log |
| python -B -u build/suite4/probe.py metadata puis build | 0 chacun, M puis I et H, 29,962 / 885,298. Échec Java volontaire attendu dans H | metadata.log et build.log |

[Politique du cycle](../../cycles/004/plan.json) errors-v1. Derniers exports locaux sous build/reprise/56b2ed455523/lf, empreinte 56b2ed4555230002ac2973668d303f32000492fc44838cb81085eeaffe422081 sur HEAD avec changements locaux. reuse.json documente le réemploi des mesures inchangées. summary.json confirme pass, quatre comparaisons requises, zéro en attente, aucune régression, full et promotion faux. Périmètre all-project-sources propre à chaque outil. Les scripts CI et collecteurs hors modules sont couverts séparément par les contrôles ci-dessus.

| Outil et profil abrégé | Méthode | Fichiers | Erreurs / avertissements | Code et preuve |
|---|---|---|---|---|
| javac 25, 408f9770 | Gradle hors ligne compileJava compileTestJava verifyModules | 76 | 0 / 0 | inconnu, javac.json complet, 45,9 s |
| Checkstyle 10.26.1, caafcf37 | checkstyleMain checkstyleTest | 76 | 0 / 0 | inconnu, checkstyle.json complet, même invocation |
| TypeScript 5.9.3, e96ae433 | npm.cmd --prefix web run check | 45 | 0 / 0 | inconnu, typescript.json complet, 2,978 s |
| ESLint 10.17.0, 54deb8f6 | npm.cmd --prefix web run lint | 34 | 0 / 0 | inconnu, eslint.json complet, 4,815 s |
| JetBrains recommandé | non mesuré | inconnu | inconnus, faibles compris | inconnu |

## UI et obligations non fonctionnelles

Chromium via Playwright 1.66.1, 320 × 800 et 1280 × 800. Pour chaque largeur, clic et parcours clavier dans des contextes séparés, avec Tab, Maj+Tab, Échap et Entrée selon la cible. Historique, build, Build checks, Back to build. En échec, accès à java, test, Diagnostic JSON et retour. Douze parcours vérifiés sur Jenkins jetable, quatre par état M métadonnées SUCCESS, I ABORTED et H FAILURE. La comparaison COMPARISON est un rendu isolé supplémentaire. Aucun obstacle constaté. Le cockpit n'est pas consommateur de cette vue Jenkins.

| Exigences | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C1–3, 001/005 | Navigation clavier et pointeur, noms accessibles, liens visibles et focus contrôlé avec contour de 3 px dans le rapport. Pas de débordement horizontal. ci/test_cluster.py:68-163 et journaux M/I/H |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1–5, 005/008 | Message textuel et statut incomplet, contraste minimal 8,89 pour 4,5 exigé. Huit analyses axe 4.14.1 sur les quatre états, zéro violation et zéro indéterminé. Cinq cas simulés de contrôle, ci/test_cluster.py:338-359, control6.log, control7.log et M/I/H |
| NFR-S-001 NFR-S-003 NFR-S-006 | C5, 001/005 | Deux jobs synthétiques, accès autorisé 200, refus croisés 403/404, refus anonymes 401/403. CheckAction.doIndex vérifie Item.READ. H et ci/test_build.py:507-519,565-575 |
| NFR-S-002 | C5, 004/005/007 | Gardes de fuite exercées, cinq consoles avec recherche du témoin et deux avec identifiants croisés, 40 JSON contrôlés sans fuite, y compris après échec. full/build.log et ci/test_build.py:475-519 |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | C2–5, 002/003/005/006 | I conserve les manifestes après deux reprises, H annonce l'expiration et conserve les étapes, doublons et absence traités dans ReportTests |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–6, 001–009 | Diagnostics et conception ci-dessus, verifyModules et frontières applicatives inchangées. Régressions sur doublons, interruption, diagnostics, V8, témoin et analyse axe dans control4 à control7 |
| NFR-C-006 NFR-C-007 NFR-C-008 | C3–6, 001/004/005/006/009 | Empreintes concordantes et réservation unique. Refus des omissions et substitutions, local-plan.log et modèle Groovy. H relit le diagnostic après nettoyage et constate son expiration |
| NFR-C-010 NFR-C-011 | C5–6, 001/005/009 | Cloisonnement des jobs et contrôle des ressources par assert_clean, tests d'échantillonnage et inventaires full/before-* et after-*. Trois piles retirées. Le suivi rattache les seules disparitions étrangères à #062. Pas de nouvelle mesure de pic concurrent |

NFR-E-005, NFR-E-006, NFR-S-004, NFR-S-007 et NFR-R-003 hors cible de cette consultation sans édition, mutation sensible ni passerelle applicative. NFR-C-002 et NFR-C-003 concernent l'ordonnancement inchangé. NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008 et NFR-W-009 appliquées à la méthode via les exigences existantes, la séparation des explorations et le réemploi contrôlé avant finale unique. Zoom manuel, lecteur d'écran, autres moteurs et charge restent exploratoires. Aucune certification WCAG.

## Synthèse, gouvernance et suites

[Registre](../../cycles/004/missions.json) valide. Mission audit634, contexte neuf, de 02 h 42 à 02 h 45 environ, plafond 20 min. Git, PowerShell, Python et iaflow doctor, capabilities et plan test. Aucun changement de produit, test, tâche ou état Git par cette mission. Seul cet index est ajouté. Modèle, coût et horaires individuels détaillés des autres missions inconnus.

Le parent a coordonné les avis distincts security634 et access634, la revue increment634, execution634, trace634 puis final634 favorables sur les preuves finales et gov634 favorable sur les mandats. Faute de place, passes locales complémentaires sans indépendance entre elles. Vague 1 périmètre et métier, vague 2 architecture, régression, robustesse, sécurité, performance, navigation et accessibilité, vague 3 couverture, vague 4 statique, exécution sur preuves et NFR, vague 5 exclue en audit, vague 6 rapprochement final. Avis indépendant synth634 transmis par le parent et retenu après vérification.

Les deux réserves sont facultatives. Surveiller la concordance du plan Jenkins avec STAGES et, lors d'un futur essai de concurrence, observer la lecture simultanée du marqueur et de la projection. Cette dernière hypothèse ne constitue pas un défaut reproduit. La revue de livraison devra documenter le parcours et la rétention dans le guide du workflow. Aucun envoi ni changement de documentation fonctionnelle dans cet audit.

B01, B02 et B03 restent couverts par 002 à 004 et les contrôles de rapport, V01 par M/I/H et B04 par 006 et les mesures de H. Les trois causes du dernier NO GO sont levées. S01 par [007](../../cycles/004/task-007.md), A01 par [008](../../cycles/004/task-008.md) et V02 par [009](../../cycles/004/task-009.md) après 007 et 008. Aucune fiche ouverte, aucune tâche à créer ou à reprendre. Conversion sans objet.
Contrôle strict par python -B .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index avec --strict, code 0, ordre vide et prochain numéro 010. Workflow story 063 et git diff --check à zéro. État final de 92 entrées détaillées.

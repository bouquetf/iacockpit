# Story 063 — NO GO

Audit UI du 28 décembre 2026 à 01 h 57, [cycle 003](../../cycles/003/suivi.md). Le témoin web et le scénario d’historique passent. Trois preuves obligatoires restent incomplètes. Aucune fuite ni violation axe démontrée.

- Cause stable : ci.jenkins.console-canary-unverified
- Cause stable : ci.jenkins.axe-incomplete-unreported
- Cause stable : ci.jenkins.missing-qualification

## Périmètre et méthode

., story/063, HEAD et base commune 0178e4379410b3e75679900dbd180ee581db6d3c. Git status détaillé initial 71 entrées, index vide, diff local sur la base de 572 ajouts et 25 suppressions dans 11 fichiers suivis de ci (broker, isolation, python_checks, Dockerfile Jenkins et runner, Jenkinsfile, prepare, step, verify.gradle et tests build/cluster). Six ajouts CI inclus, report.py, test_report.py, reports.groovy, report_test.groovy, Coverage.java et collect.cjs. Préparation, cycles, audits, consignes et conception distingués du produit. Aucun autre diff produit observé.

17/17 empreintes SHA-256 CI conformes à build/inputs-12.json par lecture binaire. Candidat local f7195f8c69886911bd5e99a19d49b121072f07511a13155af25ffef240b09927, révision 12. [Plan](../../cycles/003/plan.json) errors-v1. [Story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md) et [obligations](../../../../specification/exigences-non-fonctionnelles.md). Lecture de toutes les tâches, 001–006 terminées. Aucun renommage.

## Matrice métier et couverture

Les six critères sont obligatoires, périmètre commun 001 et 005. Les chemins de preuves abrégés M, I et H sont définis plus bas.

| Critère | Résultat requis et risque | Contrôle, observation, limites |
|---|---|---|
| C1 | Retrouver la branche, les SHA et la tentative sans confondre métadonnées et tests | M et H, ci/test_cluster.py:87–110, ci/test_build.py:472–519. Historique, absence de tests, relance et référence vérifiés. SHA testé issu de la projection et contrôlé dans le manifeste de reprise ligne 690 |
| C2 | Ordre, commande expurgée, durées, motifs et provenance du rejeu | I et H, ci/test_build.py:525,651–678. Java bloqué entre deux étapes, reprise puis réutilisation explicite. Modèle Groovy pour interruption en cours. Voir réserve de concurrence |
| C3 | Totaux et diagnostics par module et suite, doublons et erreurs | 002 et 004, ci/test_report.py:38–125,197–335, H lignes 526–548 du test. Test Java et message retrouvés après arrêt des agents. E2E et diagnostics Python contrôlés par modèles |
| C4 | Mesures, zéro, absence et écarts comparables | 006, H, ci/test_build.py:513–526. Deux valeurs numériques, référence #1 puis exclusions branche et profil. Écarts arithmétiques vérifiés dans ci/jenkins/report_test.groovy:43–48,164–171, sans assertion numérique sur Jenkins |
| C5 | Consultation partielle, droits, rétention, neutralisation | I et H, ci/test_build.py:472–491,527–558. Refus croisés, expiration et absence de marqueur dans HTML et JSON vérifiés. S01 et A01 limitent la preuve |
| C6 | Préserver le verdict #027 sans cockpit ni SonarQube | H vérifie PASS puis FAIL conservé après expiration, ci/test_report.py:335 teste une publication impossible. Vérification finale V02 en attente. Suivi après intégration #059 exclu |

## Conception et risques

SOLID. Le runner mesure, ci/report.py agrège, CheckSummary sélectionne les données puis CheckPage les rend. Aucun contrat de substitution polymorphe modifié. La projection utilise les définitions de #027 sans écrire le verdict. DRY. retain_worst porte la règle commune aux cas et documents. Le plan des étapes est aussi décrit côté Jenkins, surveiller sa concordance avec STAGES. KISS. La lecture du marqueur avant la projection dans ci/jenkins/Jenkinsfile:72–92 laisse une fenêtre si les deux arrivent entre les lectures. UNKNOWN reste conservateur sans preuve archivée, le cas simultané n’est pas reproduit. YAGNI. Aucune couche de stockage supplémentaire hors synthèse et archives du build. Ni client généré, ni contrat REST, ni migration touchés.

Robustesse et sécurité. Filtrage des noms et des diagnostics, rejet de DOCTYPE, contrôle Item.READ et CSP dans reports.groovy, archives associées au job et à la tentative. JaCoCo 0.8.13 ajouté avec empreintes dans ci/runner/Dockerfile. Collecte limitée à 512 documents, 8 Mio pour les entrées de tests et 96 Mio pour V8, tas Node de 256 Mio. Une exception de mesure donne une absence explicite. Surveiller durée et pertes de mesures. Aucun seuil de charge obligatoire applicable. Anglais conforme sur code, tests et commentaires examinés.

## Exécution et diagnostics

Preuves existantes depuis la racine, Python 3.13.7, JDK 25.0.5.1, Node local 24.22.1, Jenkins jetable. Aucune suite ni service relancés. Chemins relatifs à build/suite3 sauf mention. [Reçu 005](../../cycles/003/task-005.md).

| Commande ou test | Résultat et sortie | Preuve |
|---|---|---|
| node --check ci/runner/collect.cjs, python -B -m unittest discover -s ci -t . -p "test*report*.py", python -B tools/workflow.py --story 063 | 0 chacun, 18/18 en 1,869 s, réexécution 18/18 en 0,782 s. Correspondance NFR ancienne revue manuellement | 006/final-tests.json, recovery/unit.log |
| GroovyMain ci/jenkins/report_test.groovy, Gradle 9.9.4 | Deux groupes réussis, code non inscrit dans le journal | groovy.log |
| M, ClusterTests.test_real_cluster | 1/1, 85,326 s, 0 | candidate/metadata.log:71–80,132–137 et results.txt |
| I, BuildTests.test_cancelled_between_stages | ok, deux tentatives 12,6 et 368,7 s selon suivi. Arrêt pendant le test suivant, sans code global | candidate/build.log:125–126,183–192,233 |
| H, python -B -u build/suite3/recovery/probe.py build, BuildTests.test_build_checks_history | 1/1, 665,955 s, 0, reprise isolée image 481233d00c75 selon suivi | recovery/history.log:123–132,172–177 et time.txt |
| python -B tools/validation_plan.py build/inputs-12.json puis --status | final_ready=false, frozen=false, full=false, runtime et publication manquants, ready=false et reserved=false, révision 12. Publication ici désigne la famille du plan, aucune diffusion autorisée | build/validation-plan/state.json, V02 |

Diagnostics locaux réemployés, build/reprise/1f2df2378804/lf/{reuse,summary}.json et exports par outil. Empreinte 1f2df2378804d53d581f36003d4b6419e97080ef2c64993c1278179b5b49bc3c sur 0178e43 avec changements locaux. Quatre paires errors-v1 pass, aucune en attente, full et promotion faux. Périmètre all-project-sources des outils, hors scripts CI et collecteur Java du runner. Codes individuels non inscrits dans ces exports. Les compteurs concernent le candidat.

| Outil et version | Méthode | Fichiers | Erreurs / avertissements | Preuve et durée |
|---|---|---|---|---|
| javac 25 | Gradle hors ligne compileJava compileTestJava verifyModules | 76 | 0 / 0 | javac.json, 45,9 s |
| Checkstyle 10.26.1 | checkstyleMain checkstyleTest | 76 | 0 / 0 | checkstyle.json, même invocation |
| TypeScript 5.9.3 | npm.cmd --prefix web run check | 45 | 0 / 0 | typescript.json, 2,978 s |
| ESLint 10.17.0 | npm.cmd --prefix web run lint | 34 | 0 / 0 | eslint.json, 4,815 s |
| JetBrains | recommandée, non attestée | inconnu | inconnus, faibles compris | indisponible |

## UI et traçabilité non fonctionnelle

Chromium via Playwright 1.66.1, 320 × 800 et 1280 × 800. Depuis l’historique, ouvrir le build puis Build checks et Back to build. En échec, atteindre java, le test, Diagnostic JSON et revenir. Clic ou Tab, Maj+Tab, Échap et Entrée selon cible. M métadonnées, I annulation et H échec après arrêt des agents donnent chacun quatre parcours réussis. Vérifications par ci/test_cluster.py:32–145 et journaux M/I/H. Expiration vérifiée par HTTP. Aucun contrôle du cockpit requis pour cette vue Jenkins.

| Obligations | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C1–3, 001/005 | Navigation sans souris et retour, rôles, noms et focus visibles. M/I/H, liens actifs dans la fenêtre et contour de 3 px dans le rapport. Pas de test manuel du zoom |
| NFR-A-004 NFR-A-005 NFR-A-011 | C2–5, 001/005 | Texte de statut explicite, contraste 8,89 pour 4,5 minimum, six analyses axe 4.14.1 sans violation, analyse des indéterminés non prouvée, P1 A01. Aucune certification WCAG |
| NFR-S-001 NFR-S-003 NFR-S-006 | C5, 001/005 | H, deux lecteurs de jobs synthétiques, accès autorisé 200 et accès croisés 403/404. M/I/H refus anonymes, pile jetable |
| NFR-S-002 | C5, 001/004/005 | Zéro marqueur attendu après succès et échec. Pages et archives filtrées. I vérifie des identifiants croisés en console, H n’inspecte pas la console du témoin rouge, P1 S01 |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | C2–5, 001/002/003/005/006 | I, reprise sans modification des manifestes après deux recover, absence et indisponibilité explicites, H référence et expiration, doublons contrôlés par ReportTests |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–6, 001–006 | Revue et diagnostics ci-dessus, verifyModules et frontières inchangées du produit. Régressions ciblées dans les reçus 002–004 et 006 |
| NFR-C-006 NFR-C-007 NFR-C-008 | C3–6, 001–006 | 17 empreintes, projection étrangère rejetée par le modèle, verdict conservé, H diagnostic après nettoyage. Réservation et ensemble final à prouver V02 |
| NFR-C-010 NFR-C-011 | C5–6, 001/005 | Droits et identités distincts, contrôle des résidus par assert_clean. Comparaison binaire before/after identique pour conteneurs, volumes et réseaux. Topologie concurrente non requalifiée par ces trois tests |

NFR-E-005/006, S-004/007 et R-003 hors cible de cette consultation sans édition, mutation sensible ou passerelle applicative. NFR-C-002/003, ordonnanceur et limites de concurrence inchangés. NFR-W-001/002/003/004/005/007/008/009 régissent la méthode, exigences existantes, reprise des preuves valides, explorations séparées et finale encore absente. Aucun défaut antérieur étranger confirmé. Zoom, autres moteurs et lecteur d’écran exploratoires.

## Gouvernance et synthèse

[Registre](../../cycles/003/missions.json) valide par python -B tools/workflow.py --missions avant verdict. Mission storyvalidation063 avec contexte neuf, mandat parent sur la story entière, 15 minutes, entrée du registre rattachée à 005. Faute de place, passes locales séquentielles selon les profils. Vague 1 périmètre et métier, 2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, 3 couverture, 4 statique, exécution sur preuves, NFR et UI, 5 exclue en audit, 6 traçabilité, gouvernance et synthèse. Substitution sans indépendance entre passes. Avis favorables distincts [reprise001](../../cycles/003/task-001.md), [reprise005](../../cycles/003/task-005.md), [reprise006](../../cycles/003/task-006.md) limités à leurs tâches. Missions réservées sans preuve non comptées. Le parent assure la synthèse indépendante. Coût et modèle non relevés.

[Audit précédent](../2026-12-27-2339-0178e43/index.md). B01–B03 couverts par [002](../../cycles/002/task-002.md), [003](../../cycles/002/task-003.md), [004](../../cycles/002/task-004.md) et les régressions disponibles. B04 résolu sur le témoin Linux Node 22.20.0, 0/0 puis 275/337 fonctions soit 81,6 %, 76 résultats JUnit conservés, 006/baseline.json et linux-final.json, H confirme la mesure réelle. Cette valeur ne représente pas tout le projet. V01 a désormais ses trois scénarios. Les obligations résiduelles sont isolées ci-dessous sans rouvrir ni dupliquer 005.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [S01](S01.md) | P1 | Contrôle bloqué | story_realisation | Aucun | Prouver la confidentialité des journaux |
| [A01](A01.md) | P1 | Contrôle bloqué | story_realisation | Aucun | Examiner les résultats axe indéterminés |
| [V02](V02.md) | P1 | Contrôle bloqué | story_realisation | [S01](S01.md), [A01](A01.md) | Établir la qualification finale du candidat |

Reprise sur mandat distinct uniquement, `$validation-workflow-fr story 063 UI avec corrections fiche docs/stories/063/validation/2026-12-28-0157-0178e43/S01.md`. Aucune correction ni nouvelle boucle lancée.
## Conversion et vérifications

Passe locale qa_planification. Trois créations sans réemploi, S01 → 007, A01 → 008, V02 → 009 après 007 et 008. Première tâche disponible 007. Une seule écriture à la fois. Aucun exemple HTTP requis. Le premier contrôle de workflow a refusé le profil qa_correction pour 007. Les tâches de tests Jenkins utilisent donc story_realisation comme 005, avec relectures qa_securite puis qa_accessibilite. Relecture qa_trace pour 009. Aucune tâche exécutée.

Depuis la racine, python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/063/validation/2026-12-28-0157-0178e43/index.md --strict, python -B tools/workflow.py --story 063 et contrôle du registre passent avec code 0. Ordre 007, 008, 009, prochain numéro 010. L’avertissement de story ancienne subsiste. Git diff --check passe. État final 78 entrées détaillées, soit les quatre documents du nouvel audit et les trois tâches supplémentaires. Audit de 01 h 55 à 02 h 00 environ, Git en lecture, Python, PowerShell et iaflow doctor, capabilities et plan test. Aucune écriture produit.
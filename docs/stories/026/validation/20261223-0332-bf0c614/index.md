# Validation de la story 026 — NO GO

23 décembre 2026, audit complet de story/026-build dans .worktrees/026. Base commune et HEAD bf0c614a43cf9d8b1c3c0b2c534544659f72f712. Premier dossier. Index Git vide, six modifications et 29 fichiers non suivis au départ dont 14 fichiers CI indispensables et 15 pièces de suivi. Aucun changement étranger détecté. Préserver les nouveaux fichiers au moment de la livraison. Aucun déploiement. Les SHA synthétiques ne sont pas un commit de livraison.

## Critères et preuves

Voir [story](../../story.md), [runner](../../cycles/001/task-001.md), [courtier](../../cycles/001/task-002.md), [stratégie](../../qualite.md) et [protocole](../../non-fonctionnel.md). Les lignes de journal désignent build/fix02602-final.log. Aucun démarrage de pile pendant cet audit.

| Critère | Action et attendu | Observé |
|---|---|---|
| C1 | Soumettre un Jenkinsfile témoin, isoler les agents | ci/test_build.py:44,148-174 inspecte deux réseaux internes isolés, sans port ni montage hôte. Aucun accès indésirable observé dans le scénario. |
| C2 | Déplacer la branche, ignorer le non suivi et rejouer le SHA | ci/test_broker.py:37, ci/test_build.py:222-233, lignes 703-704. Même inventaire sur deux copies de 263cce4ed673644294d9ae58f813e373e6cedc8d. |
| C3 | Exécuter dans l’ordre les six étapes chronométrées | ci/runner/step.sh:28-63 et ci/test_build.py:201-222. Deux succès incluant Flyway, Vitest, génération sur arbre vide et contrôle du paquet. |
| C4 | Bloquer en cas d’erreur et conserver les diagnostics | Sept témoins refusés lignes 578-584. Couverture JUnit incomplète B02. |
| C5 | Relier les octets au SHA pour deux tentatives | ci/test_build.py:199-222. Empreinte vérifiée b59caa98ca07527c62c05628126dd1e5543b54d699b1c08c1bb1e5eb8f858cff, sans garantie de reproductibilité binaire. |
| C6 | Construire tous les modules et le client, identifier la rupture | Wrapper complet et refus du témoin avant packaging. Échec du diagnostic général B01 et réserve B02. |

## Conception

Jenkins ordonne, le courtier authentifie, snapshot extrait et Sandbox isole. Séparation des responsabilités et dépendances conforme au flux prévu, interface limitée à six commandes. Pas de variante à substituer. L’extension à d’autres symboles exige de modifier le classificateur B01. La découverte des modules et la collecte divergent B02. Pas de duplication métier React. La liste des étapes est répétée dans Jenkinsfile:19 et probe.py:12, sans divergence actuelle. Un contrôle de concordance constitue une amélioration facultative hors correction. Aucune abstraction spéculative constatée. Compatibilité 025 par mode metadata documenté, mode build par défaut avec courtier. Code, commentaires et tests modifiés en anglais, guide technique en français.

## Interface

UI web non applicable. Les dix appels act dans web/tests/components.test.tsx:381-456 conservent les assertions de clavier et de focus. Aucun écran, API ou droit applicatif modifié. Navigateur, dimensions, axe et saisie web hors périmètre. La consultation CLI sans couleur à 80 et 120 colonnes vérifie PASS et la largeur dans ci/test_build.py:207-222. Pas de certification d’accessibilité.

## Diagnostics et commandes

Base bf0c614 avec changements locaux, rapports sous build/. Sauf mention contraire, commandes depuis la racine. Preuves de même contenu réutilisées. Les codes des commandes initiales sont ceux des reçus. Les témoins rouges intentionnels sont exclus des compteurs nominaux.

| Outil et portée | Méthode | Code | Erreurs / avertissements | Preuve et état |
|---|---|---|---|---|
| Python 3.13, Jenkins, Docker Linux | python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build | 0 | 0 échec, avertissements non comptés | fix02602-final.log:862-864, 46 en 637,568 s |
| JDK 25, Gradle 9.9.4, Checkstyle 10.26.1 | step.sh quick, wrapper compileJava compileTestJava checkstyleMain checkstyleTest verifyModules et installWeb | 0 via pipeline | 0 bloquant détecté, compte XML inconnu | Deux PASS, contrôles obligatoires vérifiés par verify.gradle. XML Checkstyle non conservés |
| JDK 25, PostgreSQL 17, Quarkus 3.40.2 | step.sh java, contract, build, package | 0 via pipeline | 0 échec racine / 0 avertissement obligatoire détecté | 99 tests racine avec Flyway, OpenAPI 7.28.0, paquet extrait servi, assets comparés. B02 limite le bilan |
| Node 24.22.1 poste, 22.20 runner | web/ npm.cmd run check, npm.cmd run lint, npm.cmd test | 0 chacun | 0 / 0 | web26-{check,lint,test}.log, tsc, ESLint max-warnings 0, Vitest 4.1.12, 76 sur 76 en 5,54 s. Jenkins rejette le SHA historique pour act |
| PyCharm 2026.3.2 Python 3.13 Project Default | inspection copie CI, profil du projet | inconnu | 0 / 0 rapporté | validation/jenkins-live-inspect/ci26j.json, 35 empreintes identiques |
| Connecteur IDE, version non consignée | get_file_problems errorsOnly=false | sans objet | 0 / 0 rapporté | validation/ide-extra.json, huit empreintes identiques dont TSX, Jenkinsfile, Gradle et Groovy |
| Git et Python | git diff --check, git diff --cached, git merge-base bf0c614 HEAD, vérification SHA-256 des deux inventaires | 0 | 0 écart | Audit local, aucun fichier produit modifié |

Les notifications JVM et générateur relevées dans la sonde 001 proviennent des outils externes. Comptage distinct dans ci/evidence.py:67-70, sans neutralisation des avertissements React. Comptes individuels finaux inconnus. Le test historique refusé et les essais avant correction ne valident pas la copie finale.

## Non fonctionnel

| Seuil | Résultat et limites |
|---|---|
| CI-1, séparation totale et intégrité | Deux runners à 4 CPU, 8 Gio et 10 Gio temporaires chacun, PostgreSQL séparés. Topologie et empreintes conformes. Mesure RSS inconnue. Preuve complémentaire B04. |
| CI-2, aucune dépendance exécutée après échec, nettoyage | Compilation 30,510 s, rupture 31,435 s, dérive client 18,450 s, test rouge 32,068 s, warning 45,417 s, dépendance absente 19,712 s et historique 5,526 s. Assertions ci/test_build.py:106-146,176-179. Contrôle manquant essayé séparément par probe --witness skipped, code 1 attendu et ci/test_broker.py:78. Reprise tardive en défaut B03. |
| CI-3, moins de 60 s, une par branche et deux au total, 30 min maximum | build/ci3-final.json, 134 observations sur 266,385 s toutes les 2 s, détections 0,008 / 0,073 / 0,131 s. 68 observations doubles et 64 simples, trois SUCCESS et PASS. Deux SHA synthétiques dont un combiné à 031 sans valider cette story. Perte d’agent ABORTED et BLOCKED en 5,986 s, reprise liée distincte. Un chevauchement inférieur au pas reste indétectable. |

Surveiller les expirations, BLOCKED par étape, disque et durée de reprise. Le recalcul initial des empreintes pourrait relire 125 Gio pour 1 000 paquets de 128 Mio (ci/broker.py:200-214). Estimation exploratoire hors charge spécifiée, sans dépassement constaté. Avant intégration, faire relire les correctifs, les profils d’inspection et les preuves du SHA réellement livré.

La réserve initiale de qa_statique sur les métadonnées a été réexaminée. Le profil de ci26j-project est identique au fichier versionné (SHA-256 592fa944950d89bf356ce9df767ff8f9904f1e8289ef9fc641016ccfb9efc931). ci26j.out confirme le chargement et la fin. Le journal log/idea.log du même dossier atteste la fin d’indexation à 02 h 56 min 44 et le chargement des extensions Python, Groovy Scripting, Docker, JavaScript et TypeScript, Shell Script et YAML. .idea/misc.xml désigne temurin-25 et aucun Java n’a changé. Le connecteur complémentaire ne déclare pas son profil ni ses plugins. Checkstyle impose maxErrors et maxWarnings à zéro, sans ignoreFailures (build.gradle.kts:23-35). Les XML et le tar ne sont plus disponibles pour une seconde lecture. Des tâches Gradle déjà à jour peuvent être acceptées. Les preuves combinées confirment les contrôles exécutés sur le contenu testé.

Relance locale de npm.cmd run check et npm.cmd run lint par qa_statique, TypeScript 5.9.3 et ESLint 10.17.0, codes 0, aucun diagnostic. Syntaxe de 20 fichiers Python et contract.mjs vérifiée. Deux sondes Python -B du coordinateur en mémoire, code 0, reproduisent les anomalies B01 et B03. Ni injection Docker tardive ni modification produit.

## Avis et reçu de mission

[Registre](../../cycles/001/missions.json) contrôlé avec python tools/workflow.py --missions docs/stories/026/cycles/001/missions.json avant chaque lancement et avant décision. Audit audit0261 ouvert vers 03 h 21, heures de Paris approximatives. Contextes séparés sans historique, deux lecteurs simultanés au plus, aucune substitution. Chaque identifiant v026 suivi du nom ci-dessous désigne le profil qa_ correspondant. Modèles et coûts inconnus. Aucun fichier produit écrit. Les outils et preuves figurent dans les tableaux précédents.

| Heure et fenêtre maximale observée | Missions et avis |
|---|---|
| 03 h 21–23 | perimetre et metier, carte du diff et C1 à C6, B01 et B02 |
| 03 h 23–24 | regression et architecture, compatibilité 025, revue de conception et confirmation des deux écarts |
| 03 h 24–26 | robustesse et securite, CI-2 et CI-1, B03 et B04 |
| 03 h 25–27 | performance, CI-3 favorable sur échantillon |
| 03 h 26–28 | couverture, matrice des oracles reprise dans les fiches |
| 03 h 27–30 | statique puis execution, métadonnées complétées et suites nominales vertes |
| 03 h 30–31 | nonfunctional, CI-1 et CI-2 incomplets dont B05. Les spécialistes avaient analysé ces mêmes mesures en vague 2. Aucune vague corrective |
| 03 h 30–33 | trace et governance, puis synthese, avis ci-dessous |

qa_trace confirme les empreintes des trois documents de cadrage, C2 et C3 favorables, C1, C4, C5 et C6 bloqués. Aucun cycle antérieur à comparer. qa_governance confirme la séparation des missions et une reprise par tâche au premier cycle. Le coordinateur a confirmé sa décision d’étendre fix02602 au seul test React pour rendre Jenkins opérationnel dans le mandat général du lot 1. Le fichier n’a pas été nommé individuellement par l’utilisateur. Écart au prompt gelé conservé dans le registre et le reçu 002. Aucun secret visible dans les reçus. Durées individuelles de réalisation 002 et appels externes non entièrement vérifiables.

qa_synthese recommande NO GO pour les cinq blocages. Le coordinateur de validation confirme cette décision. Faire revoir humainement les frontières d’isolation. Aucun incident de confidentialité établi. Les seules écritures d’audit sont le registre, le présent dossier et les nouvelles tâches en attente.

## Fiches ouvertes

- Cause stable : ci.package.interrupted-finalization
- Cause stable : ci.modules.consumer-diagnostic
- Cause stable : ci.junit.module-coverage
- Cause stable : ci.isolation.canary-evidence
- Cause stable : ci.required-check.jenkins-witness

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P0 | à corriger | story_realisation | Aucune | Garantir la reprise après interruption de la collecte |
| [B01](B01.md) | P1 | à corriger | fix_outillage | Aucune | Identifier le module et ses consommateurs |
| [B02](B02.md) | P1 | à confirmer | fix_outillage | Aucune | Contrôler les rapports de tous les modules |
| [B04](B04.md) | P1 | contrôle bloqué | story_realisation | Aucune | Tracer la séparation des tentatives et des rapports |
| [B05](B05.md) | P1 | contrôle bloqué | story_realisation | Aucune | Démontrer le blocage Jenkins sur contrôle absent |

## Conversion en tâches

v026planification, de 03 h 33 à 03 h 35 environ, a rédigé cinq tâches dans story/. Aucune réutilisation, aucun exemple HTTP applicable, aucune résolution. Le contrôle initial proposait 003. Les profils de réalisation suivent les contraintes de cycle.py, qui exclut qa_correction comme responsable. Les tâches sont indépendantes mais les fichiers CI communs imposent un seul rédacteur à la fois.

| Constat | Nouvelle tâche | Responsable | Relecture |
|---|---|---|---|
| B03 | 003 | story_realisation | qa_robustesse |
| B01 | 004 | fix_outillage | qa_regression |
| B02 | 005 | fix_outillage | qa_couverture |
| B04 | 006 | story_realisation | qa_securite |
| B05 | 007 | story_realisation | qa_robustesse |

Contrôle strict de validation-tasks-fr et cycle.py plan 026 réussis. Ordre proposé 003 à 007, 003 disponible en premier. Aucun lancement. Audit terminé vers 03 h 35 après environ quatorze minutes.

# Story 026, vérifier le code et les contrats sur copie propre - NO GO

Le contrôle obligatoire CI-2 échoue trois fois. Le délai collectif de 700 s expire avant la fin des 16 tentatives. Aucune conclusion de fuite persistante ou de régression de B12 ne découle de cet échec.

- Cause stable : ci.tests.defects-batch-timeout

## Périmètre du 24 décembre 2026

Audit v404, Paris, [story entière](../../story.md), [plan](../../cycles/004/plan.json), [suivi](../../cycles/004/suivi.md), [conception](../../cycles/004/conception.md), [qualité](../../cycles/004/qualite.md), [protocole](../../cycles/004/non-fonctionnel.md), tâches 001–015, quatre cycles et [édition précédente](../20261223-2019-bf0c614/index.md). Racine ., branche story/026-build, base, base commune et HEAD bf0c614a43cf9d8b1c3c0b2c534544659f72f712 avec incrément non indexé. Index Git vide de changement, huit fichiers suivis modifiés et 100 non suivis au départ dont 14 CI et 86 documents. Inclure les nouveaux fichiers CI avec leurs appelants lors d’une éventuelle livraison. Aucun changement de source ou test pendant cet audit.

## Matrice et preuves

| Critère | Action, attendu et observé | Décision |
|---|---|---|
| C1 | Jenkinsfile de confiance et recoupement de la demande dans ci/broker.py:38–60,165–204. test_isolated_builds contrôle réseaux, montages et témoins des deux agents, test_job_configuration_restart couvre le redémarrage. | Vérifié sur la fixture |
| C2 | SourceTests contrôle le SHA et les liens. test_isolated_builds déplace les branches et exclut le témoin non suivi. Deux copies CI-3 du même SHA donnent le même inventaire f98907a0bf… et six PASS chacune. | Vérifié |
| C3 | ci/runner/step.sh:30–68 exécute quick, java, web, contract, build et package. CI-3 donne les six durées et Flyway, 99 tests Java dans 13 suites par copie, PostgreSQL 17 jetable. Les contrôles négatifs restent incomplets. | Nominal vérifié, CI-2 bloqué |
| C4 | Les refus doivent bloquer sans perdre les diagnostics. B09–B12 vérifiés ci-dessous. test_defects s'arrête avant la vérification des motifs, des dépendances, de la durée et des résumés à 80 et 120 colonnes. | Bloquant |
| C5 | ci/test_build.py:664–817 contrôle séparation, sept JSON et consoles, SHA et empreintes des paquets. Aucune fuite observée. Le contrôle par marqueurs ne couvre pas le contenu des JAR ni toute la sortie du courtier. | Vérifié dans le périmètre CI-1 |
| C6 | Le wrapper racine vérifie les modules et npm, y compris sur un module synthétique supplémentaire. Les cas de diagnostic consommateur ne passent pas toutes leurs assertions finales. | Bloquant |

UI web non applicable. Les dix interactions ProjectList dans web/tests/components.test.tsx:381–456 sont enveloppées dans act, avec maintien des assertions de focus et de clavier, extension documentée au cycle 001. Aucun parcours, écran, droit ni contrat applicatif modifié. Pas de test navigateur, viewport, axe ou saisie web. La sonde HTTP du paquet ne démontre ni rendu ni accessibilité. Les résumés CLI après annulation ont été contrôlés à 80 et 120 colonnes.

## Rapprochement des fiches

- B09, tâche 012. Le chemin warning/.test.tsx passe, les avertissements réels restent bloquants. Trois tests Vitest de EvidenceTests et test_job_name_protocol ont donné quatre succès code 0 en revue. Linux, 77 tests Vitest lors de la caractérisation a412.
- B10, tâche 013. Diagnostic de tâche Gradle échouée ou avertissement React avec code 0 refusé avant réponse et après deux reprises. ci/evidence.py:82–134,244–275, ci/broker.py:211–230, test_quick_diagnostic_recovery.
- B11, tâche 014. À 64 caractères le courtier répond, à 65 refus avant soumission en ligne et hors ligne. ci/source.py:56, ci/jenkins/init.groovy:47, ci/broker.py:39, build/a414-probe-after.log. Les anciens jobs longs requièrent un renommage.
- B12, tâche 015 conservée ouverte sans modification. Après expiration confirmée à 61 s, quick PASS inchangé, interruption explicite sans premier paquet, successeur sur le même agent avec six PASS, deux reprises stables. Avant et après échéance, démarrages à 0,986 et 1,258 s après admission. build/a415-after.log et tests test_cancelled_between_stages et test_cancelled_after_expiry dans les deux suites finales.
- Sonde complémentaire build/v404-expiry.log, python -B - code 0. AdmissionTests.after_quick, registre running, horloge +61 s, nettoyage simulé puis deux nouvelles instances de Broker.recover. En session sans confirmation, waiting for prerequisite. Après reprise, deux fois interrupted, retry required, zéro requête Jenkins et registre toujours running. Le motif décrit l’interruption locale après nettoyage exclusif, sans déduire une annulation Jenkins ou rejouer une étape, conformément à ci/README.md:178 et ci/test_broker.py:844–876. Les premiers essais de sonde ont échoué sur accès temporaire, séparation du dépôt ou simulation incomplète. Aucun de ces essais ne vaut preuve produit.
- Les témoins ciblés des quatre fiches précédentes sont favorables, sans validation E2E finale complète de B10. La condition de suite entièrement verte de 015 reste bloquée par B13. Aucune clôture dans cette passe. Les autres fiches historiques ne sont pas déclarées revérifiées individuellement.

## Conception

SRP et DIP conformes à l’ADR 002. Jenkins ordonne, le courtier contrôle l’identité, Sandbox isole et Evidence archive. ISP et LSP, le contrat run de ci/isolation.py:165–190 satisfait ci/broker.py:209–215, une seule implémentation de production. OCP et DRY, comparer l’ordre de ci/jenkins/Jenkinsfile:19 à ci/runner/probe.py:12 pour détecter les dérives. Le courtier rejette déjà les écarts. KISS et YAGNI, aucune couche supplémentaire justifiée.

Hors critères figés, étendre les témoins aux JAR et au journal du courtier, contrôler l’unicité des jobs dès Config.read comme Jenkins le fait déjà et harmoniser la relecture JUnit de build avec java. La collecte vérifie les deux étapes dans ci/isolation.py:173–178. La relecture ci/evidence.py:244–255 ne réévalue que java. Modifier ensemble un rapport et son empreinte dans le manifeste privé sort du scénario de confiance. Aucun faux succès démontré dans le flux normal.

## Diagnostics, exécution et limites

Même révision locale que ci-dessus. Commandes à la racine, journaux sous build/. Les reçus des [tâches 012](../../cycles/004/task-012.md), [013](../../cycles/004/task-013.md), [014](../../cycles/004/task-014.md) et [015](../../cycles/004/task-015.md) distinguent les reprises et les preuves antérieures. Aucun changement de code postérieur aux deux suites n’a été observé.

| Outil et périmètre | Commande, preuve et code de sortie | Erreurs / avertissements et statut |
|---|---|---|
| Git 2.45.1, Python 3.13.7, Node, shell | git diff --check, compilation en mémoire -Werror des 20 fichiers Python, node --check ci/runner/contract.mjs et sh -n ci/runner/step.sh, 0 | 0 / 0. Code et tests en anglais. Aucun message de commit. |
| Temurin 25, Gradle 9.9.4, Checkstyle 10.26.1 | .\gradlew.bat --version code 0, checkstyle-c3.log 17 tâches réussies dont compilation, checkstyleMain, checkstyleTest, verifyModules. Contrôle antérieur complété par quick sur copies fraîches via step.sh:33. | 0 / 0 dans trois XML locaux, 37/18/2 fichiers, test foundation sans source. Huit XML par paire dans a415-*samples.jsonl, 37/18/2/1 par copie. Notification externe de chargement natif du lanceur JVM distinguée des contrôles du dépôt. |
| Node 22.20.0 en image, TypeScript 5.9.3 et ESLint 10.17.0 | npm --prefix web run check et lint, seuil zéro, web26-*.log, trois quick PASS. npm --prefix web test, comparaison du client et gradle build dans le runner, succès. | 0 / 0 obligatoires détectés, compteurs bruts des notifications externes inconnus. |
| PyCharm 2026.3.2, Project Default | validation/jenkins-live-inspect/a415b.json et .out, code 0. 40 empreintes concordantes dont 35 fichiers CI, quatre documents et le profil. Indexation terminée, idea.log:33819. | 0 / 0, faibles inclus. |
| Connecteur JetBrains, SDK 25 | get_file_problems errorsOnly=false avec chemins absolus, sept fichiers inchangés de v303-ide.json dont verify.gradle et TSX, init.groovy actualisé et vérifié par a414-ide.json et a414-hashes.txt. Code sans objet. | 0 / 0 remonté. Profil individuel non exposé. Requête supplémentaire Groovy interrompue sans réponse, preuve actuelle conservée par empreinte. |
| Python, Docker 29.9.2, Compose 5.6.1 | python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build. a415-suite.log et a415-retry-suite.log, codes 1 en 2340,439 et 2488,622 s. | 75/76 deux fois, un échec test_defects, avertissements non comptés. Ciblés 31/31 et 29/29, codes 0, a415-after.log et a415-unit-final.log. |
| Rejeu isolé | python -B -m unittest -v ci.test_build.BuildTests.test_defects, x415-isolated.log, 729,941 s, code 1. | 0/1, quatre conteneurs encore actifs lors du contrôle. x415-clean.log sans résidu après démontage. |
| CI-3, Python et Docker | python -B - avec le contenu de build/v303-ci3.py et nom de sortie v404-ci3.json. Accès initial au moteur refusé, exécution autorisée code 0, démontage terminé. | 3/3 et 18 étapes PASS. Voir v404-ci3.log. qa_execution a reconstruit les trois inventaires par git ls-tree, git cat-file --batch et Python, code 0. Empreintes concordantes pour 1 202 fichiers puis 1 204 avec le module synthétique. Nombre Vitest et cache non déductibles de cette sonde. |

## Non fonctionnel

Une série sans préchauffage dédié dans une installation isolée, dépôts synthétiques jetables, image locale sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4. Les témoins n’impliquent aucune autre story. Aucun coût monétaire exposé.

| Risque et objectif | Mesures et méthode | Résultat |
|---|---|---|
| CI-1, isolation et budget initial 4 CPU, 8 Gio, 10 Gio temporaires par runner | a415-report.txt, deux séries de 171 échantillons, x415-report.txt 227 relevés. Pic mémoire 2 830 135 296 octets, temporaire observé 860 196 Kio, quota 400000/100000 avec bridage. | Favorable sur les contrôles d’isolation et quotas configurés. Estimation courte jusqu’à 4,052 CPU, conformité instantanée inconnue. Budget de surveillance, sans extrapolation. |
| CI-2, refus, zéro dépendance exécutée et nettoyage | Sur x415-report.txt, 12 refus terminés, historical et accessor en cours, foundation et gateway-red en file. assert_clean empêche les assertions des 16 cas et les cinq essais suivants de check_skipped_control et check_quick_diagnostics (skipped, rapport surdimensionné, react, failed-task et gateway-green). | Échec B13. Les refus observés ne compensent pas les assertions manquantes. |
| CI-3, détection <60 s, une exécution par branche, deux globales, 30 min par tentative | Deux branches main et review au SHA synthétique 8fc1b844f puis main à 1bf08f0ad. Détections 0,047 / 0,185 / 0,251 s. 228 observations espacées d’environ 2 s, total 454,745 s. test_lost_agent et reprises séparés réussis dans les deux suites. | Conforme sur l’échantillon, maximum deux branches distinctes. Les intervalles entre relevés ne sont pas observés. |

Surveiller attente par branche, durées par étape, bridage, saturation disque, temps de reprise et compteurs d’orphelins. La relecture des paquets sous verrou peut croître avec l’historique, jusqu’à 128 Mio par paquet. Pas de charge prolongée. L’équipe conserve la décision d’intégration.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B13](B13.md) | P1 | À corriger | story_realisation | Aucune | Terminer les seize refus et le contrôle ignoré avec nettoyage vérifié |

## Missions et indépendance

[Registre](../../cycles/004/missions.json) contrôlé par python tools/workflow.py --missions avant chaque délégation et avant verdict. v404 story_validation commencé à 03 h 25, plafond 98 minutes. Même révision et matrice pour tous, contextes neufs sans historique, une place disponible en série. Identifiants v404 suivis du suffixe du profil qa_. Heures approximatives Paris du lancement au retour, six minutes au maximum par mission de lecture. Modèles et coûts non exposés. Aucune substitution. Seul v404 tient le registre, pilote CI-3, l’inspection complémentaire et la sonde de reprise, et écrit les rapports et la conversion. Aucun agent n’a corrigé le produit ni publié. Les opérations sur les dépôts synthétiques sont confinées aux fixtures.

| Vague | Missions | Outils et résultat |
|---|---|---|
| 1 | perimetre 03 h 25–26, metier 26–27 | Git, lecture des contrats et matrice C1–C6, interface non touchée. |
| 2 | regression 27–29, architecture 29–31, robustesse 31–32, securite 32–33, performance 33–34 | Tests Python et lecture des sources, journaux et mesures. B09–B12 ciblés favorables, risques secondaires et délai collectif. |
| 3 | couverture 34–35 | Lecture des assertions. Contrôles métier non atteints. |
| 4 | statique 35–37, execution 37–39, nonfunctional 39–40 | Diagnostics CLI et IDE, inventaires et mesures recoupés, CI-2 bloquant. |
| 5 | Sans objet | Audit sans correction. |
| 6 | trace 40–42 | B13 nouvelle cause par comparaison aux cycles 002 et 003, récurrence Vitest non observée, empreintes IDE concordantes. |
| 6 | governance 42–43 | Registres de préparation et des quatre cycles valides, auteurs et lecteurs distincts, reprise et prolongations documentées. Aucun dépassement observé. L’isolation effective et les coûts restent invérifiables sur déclaration. Dernier cycle autorisé. |
| 6 | synthese 43–43 | NO GO indépendant, preuves finales cohérentes. B13 bloque les assertions de C3, C4, C6 et CI-2. Revoir humainement le budget temporel. Verdict confirmé par v404 après contrôle du registre. |

Sur mandat explicite uniquement, reprise ciblée possible avec `$validation-workflow-fr story 026 avec corrections fiche docs/stories/026/validation/20261224-0343-bf0c614/B13.md`. Aucune reprise lancée.

## Conversion en tâches

v404planification, qa_planification en contexte neuf, 03 h 44–46, même périmètre et révision. Contrôle préliminaire code 0, numéro 016 disponible. Un seul prompt créé. Aucun exemple HTTP requis. Aucune exécution, clôture ou correction.

| Constat | Tâche | Décision | Responsable | Relecture | Dépendances |
|---|---|---|---|---|---|
| B13 | 016 | Création P1 | story_realisation | qa_robustesse | Aucune |
| B12 | 015 | Réemploi P2 sans écrasement, empreinte du plan initial inchangée | story_realisation | qa_robustesse | Aucune déclarée |

Le contrôle strict par python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/026/validation/20261224-0343-bf0c614/index.md --strict et le plan par python .agents/skills/story-loop-fr/scripts/cycle.py plan 026 ont rendu 0. Profils et liens vérifiés. Ordre 016 puis 015, numéro suivant 017. Les deux tâches sont disponibles au plan. Sérialiser les écritures sur ci/test_build.py. B13 empêche la validation complète de 015, dont les témoins ciblés sont favorables. Ne pas rejouer de correction de B12 sans anomalie confirmée. Audit terminé vers 03 h 46 après environ 21 minutes.

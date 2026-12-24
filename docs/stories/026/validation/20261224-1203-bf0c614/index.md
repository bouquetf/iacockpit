# Story 026, audit 006 du 24 décembre 2026 - GO avec réserves

Le candidat local franchit les six critères dans les scénarios vérifiés. La suite commune réussit 87 tests sur 87. Les deux copies du même SHA ont le même inventaire et le même verdict. Les archives diffèrent. Chaque empreinte correspond à son propre paquet testé. Ne pas substituer une reconstruction au paquet retenu.

## Périmètre et méthode

[Story](../../story.md), 001 à 017 terminées, [plan](../../cycles/006/plan.json), [qualité](../../cycles/006/qualite.md), [protocole](../../cycles/006/non-fonctionnel.md), [audit précédent](../20261224-1104-bf0c614/index.md). Le 24 décembre 2026 à ., story/026-build, base produit et HEAD bf0c614a43cf9d8b1c3c0b2c534544659f72f712 avec incrément local. git diff --cached vide, git diff et git status --short --untracked-files=all au départ, 17 modifications et 131 nouveaux fichiers. Inclure les 14 nouveaux sous ci/ en plus des sept modifications CI et du test TSX. Les 115 autres fichiers documentaires de 026 et l’outillage 056 (skills, profil, tools et guide) sont distincts. git merge-base master HEAD donne 8661456, base des comparaisons de diagnostics uniquement. Le socle 025/030 intermédiaire est hérité. Le SHA HEAD seul ne reproduit pas 026.

## Matrice métier et couverture

Références de lignes du journal build/c606-suite.log. Exécutions sur dépôts synthétiques avec le pipeline local de confiance.

| Critère | Action, risque et résultat | Preuve |
|---|---|---|
| C1 | Jenkinsfile candidat ignoré, deux agents dédiés, runner sans accès direct au contrôleur, à la clé ou au socket selon les témoins | ci/jenkins/Jenkinsfile:10-23, ci/isolation.py:145-165, ci/test_build.py:743-768, journal 1396-1477 |
| C2 | Branche déplacée, témoin local exclu, deux copies du SHA 5fa30a48, source f3e66588 et client 1a92e033 identiques | ci/snapshot.py:78-112, ci/test_build.py:820-855, journal 1482 et 1485 |
| C3 | quick, java, web, contract, build, package réussissent dans cet ordre sur chaque copie avec durées, migration Flyway et comparaison OpenAPI du serveur lancé | ci/runner/step.sh:28-62, ci/runner/contract.mjs:80-99, journal 1462-1485 |
| C4 | Dépendances bloquées en cas de refus, panne ou perte d’agent, conservation du dernier manifeste sous verrou durable, diagnostics après nettoyage | ci/evidence.py:167-201,340-367, ci/test_broker.py:76-206,928-971, journal 368,397,403,1316-1346,1597,1712-1730 |
| C5 | Séparation des marqueurs contrôlée. SHA demandé et testé identiques. Empreintes vérifiées 74eab897 et ce8e7292. CI-1 exige leur recalcul par tentative. Identité binaire entre tentatives non exigée et non observée, cause non établie | ci/evidence.py:143-160, ci/test_build.py:743-830, journal 1474-1485 |
| C6 | Rupture foundation ou consommateur signalée en quick, gateway-red avec consommateurs inconnus hors graphe, gateway-green jusqu’au paquet, build racine complet | ci/runner/verify.gradle:13-49, ci/evidence.py:42-81, journal 1317,1324-1326,1356 |

UI non applicable. web/tests/components.test.tsx:378-457 utilise act dans les tests sans changement d’écran, droits, API ou données. Aucun parcours navigateur, clavier ou axe requis. Résumés CLI relus à 80 et 120 colonnes.

## Écarts précédents

- [B12](../20261223-2019-bf0c614/B12.md), [015](../../cycles/006/task-015.md) résolu sur les deux annulations avant et après expiration, successeurs sur le même agent en 0,39 et 1,44 s, motifs conservés après deux reprises.
- [B13](../20261224-0343-bf0c614/B13.md), [016](../../cycles/006/task-016.md) résolu sur les seize refus et cinq essais complémentaires, quatre lots sous 480 s. Sonde complémentaire antérieure python -B -m build.c505-interrupt, code 0 selon audit 005, expiration provoquée à 18 s, deux actifs et deux en file dans build/c505-interrupt.log. Une requête déjà engagée peut dépasser la boucle de sondage.
- [B14](../20261224-1104-bf0c614/B14.md), [017](../../cycles/006/task-017.md) résolu sur les deux contrôles. Avant, refus 5 puis collision. Après, lecteur Windows réel, refus persistant en 0,501 s, première erreur conservée, aucun temporaire propre sur erreur gérée. Comparaison build/a617, trois fichiers modifiés et isolation.py inchangé. Perte réelle d’agent après observation du SHA sous 30 s, ABORTED, quick BLOCKED, reprise liée après perte au paquet. Cause historique commune non démontrée. B01 à B11 sans réouverture, non tous revérifiés individuellement.

## Exécution et risques non fonctionnels

À la racine, Python 3.13.7, JDK 25.0.5.1. Image d8a2fb2886d4 avec Java 25, Gradle 9.9.4, Quarkus 3.40.2, Node 22.20.0, npm 10.9.3, générateur 7.28.0 et PostgreSQL 17 privé. Les commandes applicatives ont été exécutées avant l’audit. Aucune suite relancée. Comparaison SHA-256 indépendante des 36 entrées build/c606-input.json, zéro différence.

| Contrôle | Résultat et preuve |
|---|---|
| python -B -m unittest ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests | 35 verts en 3,425 s selon i617, code numérique non consigné séparément |
| python -B -u -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build | build/c606.py et c606-suite.log:1775-1778, 87/87 sans ignoré, 2136,723 s, code 0, unchanged=True |
| Java et build complet, Vitest, OpenAPI et paquet | journal 1462-1485, commandes ci/runner/step.sh, PASS des six étapes sur deux agents. 99 tests racine et un foundation par copie, zéro échec, erreur ou ignoré, Flyway confirmé. Compteurs Vitest et effet du cache inconnus. |
| CI-1 | 402 relevés sur 28 identifiants dans build/c606-samples.jsonl. 4 CPU configurés (NanoCpus 4 000 000 000, journal 1458-1459, ci/test_build.py:721), pics par intervalle court de 4,02 et 3,98 CPU estimés à partir de compteurs espacés de 2 à 2,31 s (1478-1479, ci/test_build.py:222-229). Cette estimation ne remet pas en cause le quota. Sur le relevé externe distinct, le parent calcule par identifiant un maximum de 3,5515 CPU sur un intervalle, 3,225 sur trois et 2,812 sur cinq. Pas de dépassement durable établi. Par ailleurs, maximum mesuré par runner 3 372 056 576 octets mémoire et 860 188 Kio temporaires sous 8 et 10 Gio. Pics entre relevés et charge hôte inconnus. Deux consoles et 14 JSON contrôlés. Pas d’inspection exhaustive des JAR. |
| CI-2 | 159,1 / 176,6 / 113,5 / 111,6 s et cinq essais complémentaires, refus attendus et nettoyage vérifié. Arrêts et reprises ci-dessus. Aucun conteneur ou réseau résiduel observé selon le reçu 017. |
| CI-3 | python -B -u -m build.c606-ci3, code 0 selon 017. build/c606-ci3.json, trois succès en 230,337 s, détection 0,008 / 0,065 / 0,118 s sous 60 s. Une exécution par branche au plus et deux au total sur 116 observations toutes les deux secondes, sous 30 minutes par tentative. Chevauchements plus courts invisibles. |

## Conception et compatibilité

ADR 002, séparation entre pipeline, courtier, runner et validation. SRP et DIP, la lecture des archives dépend de la préparation de l’image via ci/evidence.py:15 et ci/runner/probe.py:10. Isoler les constantes à la prochaine évolution. OCP et DRY, ordre dupliqué dans ci/jenkins/Jenkinsfile:19 et ci/runner/probe.py:12. Une divergence entraîne un refus sûr dans ci/broker.py:193-196. Tester leur parité. ISP et LSP, requêtes étroites par étape et aucune hiérarchie substituable à vérifier. KISS et YAGNI, contrôles justifiés aux frontières XML et manifeste, sans nouvelle abstraction nécessaire. Aucune duplication métier API/UI.

SQLite v4 et formats HTTP conservés. Le mode build exige le courtier. Pour le retour metadata et la mesure historique Accepted, voir ci/README.md:151-158,180. Réviser avant migration les noms de job dépassant 64 caractères. Un renommage ne transfère pas la relance des anciennes tentatives (ci/test_cluster.py:176-228). Migration sur volume 025 historique non testée.

## Diagnostics statiques

Politique regressions-v1 du cycle 006. build/pair606.py, python -B tools/diagnostics.py --target master avec --snapshot puis paire de rapports référence et candidat pour chaque outil. Cible b10e1de08fffccfe6e7b0a13e5ac4364c8db96b8, mode local. Référence 8661456772fb0cf324223c83443c0154e36165ee, empreinte 830244c538ee2cf7ec45225715d6463fe59c8e9b4e9e7ef5278b62f9b1b4cc31. Candidat bf0c614a43cf9d8b1c3c0b2c534544659f72f712 local, empreinte 5e401db354c1fbf3c7b0661ad0be7ae5b8b8157d634a2880493430f690714f5e. build/pair606/start.json et end.json identiques. Empreinte globale de collecte antérieure à la mise à jour des documents et du registre. Vérification indépendante des 110 entrées du candidat sur disque et des 75 blobs de référence via git show, aucune divergence. Référence sans ci/, inventaire vide pour cet outil. Versions, profils et périmètres concordants. Profils web normalisés LF.

| Outil, méthode et preuve build/pair606 | Code collecte et comparaison | Erreurs / avertissements | new | worsened | unchanged | improved | resolved |
|---|---|---|---|---|---|---|---|
| PyCharm 2026.3.2, inspect.bat Project Default, 35 fichiers ci, candidate/inspection.log et ide.json | 0 / 0 | 0 / 0 faibles compris | 0 | 0 | 0 | 0 | 0 |
| ESLint 10.17.0, web, eslint.config.js, --report-unused-disable-directives --max-warnings 0, eslint.json | 0 / 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| TypeScript 5.9.3, web, tsconfig.json, --noEmit, tsc.json | 0 / 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0 |

SHA-256 Project Default 592fa944950d89bf356ce9df767ff8f9904f1e8289ef9fc641016ccfb9efc931, ESLint 54deb8f627f8703a43e95cfe9222aa197791608ec686d04359af61abed11861f, TypeScript e96ae433723c713cf2af2d694405af4fd0faae9e6b7222c76e83f7b59820e074. Aucune alerte produit constatée. Notifications externes de la JVM sur le partage de classes PyCharm et l’accès natif de gradlew --version. Inspection sur copie, candidate/results/.descriptions.xml recense notamment 115 inspections Python, 110 JavaScript, 23 YAML, 9 Dockerfile et 2 Shell Script activées. Profondeur réelle par fichier inconnue. Pas d’entrée Groovy dédiée. Sept empreintes sur huit concordent dans v303-ide.json, dont verify.gradle et Jenkinsfile, init.groovy remplacé par la preuve a414. Compléments IDE sans changement de contenu pour init.groovy (build/a414-ide.json et a414-hashes.txt) et components.test.tsx (build/v303-ide.json, get_file_problems errorsOnly=false, 0 diagnostic, SHA-256 65751319dd19c742cee99374d940950227b5714054305ee4cb5fcf9bc46af9cf). Le connecteur ne précise pas le profil et ne constitue pas une paire IDE web. Les deux comparaisons web couvrent lint et typage.

Java inchangé dans 026. quick, wrapper Gradle hors ligne --warning-mode=fail, installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules et npm --prefix web run check puis lint. Deux succès, code individuel non exporté, aucun diagnostic bloquant. Checkstyle 10.26.1, huit XML échantillonnés avant nettoyage, 37/18 fichiers main/test à la racine et 2/1 foundation par copie, zéro erreur ou avertissement sur les deux identifiants 11955460 et 19e30b05 dans build/c606-samples.jsonl. Aucune paire Java revendiquée. Anglais respecté dans les changements produit examinés. Aucun message de commit.

## Missions et indépendance

[Registre](../../cycles/006/missions.json) contrôlé par python tools/workflow.py --missions avant chaque délégation et avant verdict. L’erreur de sérialisation des quatre entrées initiales a été corrigée avant tout lancement en conservant les déclarations. v606, story_validation, début 11 h 53 Paris, plafond 22 min. Chaque mission v606 suivie du suffixe ci-dessous correspond au profil qa_ du même suffixe, quatre minutes maximum en contexte neuf sans historique. Heures arrondies. Mêmes révision et critères. Les lecteurs ont consulté code, Git et preuves locales sans écrire. Aucune substitution. Collecte pair606 antérieure par le parent. v606 écrit uniquement le registre et l’index. Modèles, coûts et isolation effective non attestés.

| Vague | Missions et horaires | Avis |
|---|---|---|
| 1 | perimetre et metier 11 h 53-54 | C1 à C6, incrément local indispensable, aucun impact UI |
| 2 | regression 11 h 54-55, architecture 11 h 55-56, robustesse 11 h 55-56, securite 11 h 56-57, performance 11 h 56-57 | Conception, migration et limites exposées ci-dessus. Reprise et isolement favorables sur les essais. |
| 3 | couverture 11 h 57-58 | Matrice favorable, test Windows effectivement exécuté. Couverture à renforcer facultativement pour les sorties d’échec et le verrou réel en intégration. |
| 4 | statique 11 h 58-59, execution et nonfunctional 11 h 59-12 h 00 | Trois comparaisons favorables, seuils et suite vérifiés. Java sans diff de sources, compilé et testé en consommateur. XML résumés dans les échantillons, originaux non conservés après démontage. |
| 5 | Sans objet | Audit sans corrections. |
| 6 | trace et governance 12 h 00-01 | Empreintes concordantes, causes 004 et 005 levées sur le candidat local. Mandats conformes, auteur et relecteurs distincts, reprise explicite, deuxième cycle sur deux. Aucune exposition constatée dans les pièces examinées. |
| 6 | synthese 12 h 01-03 | GO avec réserves facultatives confirmé après contrôle des 110 et 36 empreintes, des compléments IDE et des trois essais CI-3. |

## Réserves facultatives et supervision

Aucun défaut obligatoire ouvert. Les pistes suivantes sont hors des corrections de 026 et ne conditionnent pas la validation.

- Surveiller la durée de redémarrage, les octets relus, la file et les erreurs de publication. ci/broker.py:282-293 et ci/evidence.py:306-345 relisent les archives avant ouverture des voies. Mille paquets de 128 Mio représenteraient 125 Gio à relire. Estimation sans saturation démontrée.
- Après arrêt brutal du processus en pleine écriture d’un rapport intermédiaire, un fichier privé quick.json.pending pourrait subsister. ci/evidence.py:340-367 traite explicitement le manifeste et le paquet. Distinguer ce scénario théorique des erreurs gérées de 017. Contrôler les résidus après deux reprises exclusives.
- Pour élargir les témoins, vérifier un marqueur synthétique stdout/stderr sur refus réel, l’absence du témoin non suivi dans les deux extractions et un lecteur Windows réel pendant une session complète. Les tests actuels contrôlent l’archive, les journaux nominaux et le verrou réel séparément.
- Avant intégration, revoir la migration 025 et l’inventaire des fichiers livrés, conserver les journaux avec leurs empreintes et revalider en cas de changement du code. Décision d’intégration réservée à l’équipe.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucune fiche ouverte, aucun nouveau prompt, aucun exemple HTTP. Sans conversion applicable, aucune mission de planification. Aucune correction, publication ou boucle lancée.

Contrôle final à 12 h 03 après environ dix minutes. python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/026/validation/20261224-1203-bf0c614/index.md --strict, python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 026 et registre, codes 0. Aucun ordre en attente, prochain numéro 018. Liens vérifiés.

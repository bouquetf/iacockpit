# Story 026, audit 005 du 24 décembre 2026 - NO GO

La suite commune donne 80/81. Avant la panne prévue par test_lost_agent, testedSha reste absent pendant 30 s. Le rejeu isolé réussit. La publication Windows sous lecture concurrente laisse un temporaire bloquant. Le lien avec cet échec de suite est plausible et reste à confirmer.

- Cause stable : ci.evidence.windows-pending-replace
- Cause stable : ci.tests.lost-agent-start

## Périmètre

[Story](../../story.md), tâches 001 à 016, [plan](../../cycles/005/plan.json), [qualité](../../cycles/005/qualite.md), [protocole](../../cycles/005/non-fonctionnel.md), [audit précédent](../20261224-0343-bf0c614/index.md). Racine ., story/026-build, base, ancêtre commun et HEAD bf0c614a43cf9d8b1c3c0b2c534544659f72f712. Index Git vide de changement, 17 modifications et 116 fichiers non suivis au départ. Inclure les 14 nouveaux fichiers CI avec Jenkins, le runner et les tests à la livraison. Isoler l’outillage transversal 056 (skills, profil, tools et guide) hors produit 026. Code et tests en anglais, aucun message de commit.

## Matrice

| Critère | Action et résultat observable | Avis |
|---|---|---|
| C1 | Jenkins de confiance, deux agents et montages contrôlés malgré le Jenkinsfile soumis. ci/jenkins/Jenkinsfile:1-24, ci/isolation.py:145-165, test_isolated_builds. | Conforme sur fixture |
| C2 | Branche déplacée, témoin local exclu, copies au SHA 63c3798e, même empreinte source f3e66588. ci/snapshot.py:52-78 et build/c505-suite.log:1476,1479. | Conforme |
| C3 | quick, java avec Flyway et PostgreSQL 17, web, contract, build, package. Six PASS avec durées sur chaque copie, même journal lignes 1456-1467. | Conforme |
| C4 | Dépendances bloquées et diagnostics vérifiés après refus et annulation. Sous Windows, la publication après échec de remplacement peut rester bloquée, ci/evidence.py:165-173. | B14 bloquant |
| C5 | SHA demandé et testé identiques, empreinte du paquet f702fb8a sur les deux essais. Séparation contrôlée dans ci/test_build.py:743-782. | Conforme aux témoins, sans inspection exhaustive des JAR |
| C6 | Module et consommateur identifiés avant packaging, notamment gateway-red, compilation et gateway-green. ci/test_build.py:527-607,676 et build/c505-suite.log:1350. | Conforme |

UI non applicable. web/tests/components.test.tsx:381-456 encadre les interactions par act sans changement d’écran, droits, contrat ou saisie. Aucun navigateur, viewport ou axe. Les résumés CLI après nettoyage restent lisibles à 80 et 120 colonnes.

## Rapprochement

[B12](../20261223-2019-bf0c614/B12.md), [015](../../cycles/005/task-015.md). Avant et après expiration, successeur sur le même agent en 1,25 et 1,04 s, six PASS puis deux reprises. [B13](../20261224-0343-bf0c614/B13.md), [016](../../cycles/005/task-016.md). L’ancien délai collectif de 700 s échouait à 12/16. Les quatre lots vérifient les seize refus et les cinq essais complémentaires aboutissent. Les deux tâches restent ouvertes jusqu’à la suite verte commune. Aucun doublon, aucune clôture. Les anciens constats B01 à B11 ne sont pas tous revérifiés individuellement.

## Mesures et exécution

Commandes à la racine, journaux locaux sous build/. Python 3.13.7, JDK 25.0.5.1, Gradle 9.9.4, image d8a2fb2886d4. Les 36 empreintes c505-input.json ont été recoupées avec les fichiers locaux. Pas de nouvelle suite pendant l’audit.

| Contrôle | Résultat et limites |
|---|---|
| python -B -m unittest -v ci.test_build.BatchTests ci.test_build.ModuleReportTests ci.test_build.RunnerSamplingTests | 8/8 en 0,037 s, code 0. |
| python -B -u -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build | c505-suite.log:1581,1626-1638, code 1 en 1774,981 s. FileExistsError côté agent2 puis Build did not start à ci/test_build.py:388 avant arrêt. |
| python -B -u -m unittest -v ci.test_build.BuildTests.test_lost_agent | c505-lost.log, 1/1 en 573,361 s code 0. Ne remplace pas le résultat collectif. |
| python -B -m build.c505-lock2 | c505-lock.log, exceptions capturées, code non consigné. Refus 5 puis FileExistsError. Dans c505-lock2, original initial, temporaire prepared. L’appel de ci/isolation.py:161-163 peut échouer, puis ci/broker.py:216-250 et ci/evidence.py:226 réessayer la sauvegarde et masquer la première erreur. |
| python -B -u -m build.c505-interrupt | c505-interrupt.log, code 0. Expiration attendue après 18 s, deux actifs, deux en file, quatre identifiants, SHA et états conservés. |

| Risque | Mesure sur pile jetable | Avis |
|---|---|---|
| CI-1 | Deux copies synthétiques, 136 relevés c505-samples.jsonl, 4 CPU configurés, maximum observé 2 860 650 496 octets et 860 164 Kio temporaires pour budgets 8 et 10 Gio. | Favorable, pics entre relevés et durant les refus inconnus |
| CI-2 | 171,9 / 187,3 / 126,3 / 112,1 s. Quatre nettoyages vérifiés et aucun conteneur ni réseau du propriétaire après interruption. | Favorable sur ces essais |
| CI-3 | v404-ci3.json, trois demandes en 454,745 s, détection 0,047 / 0,185 / 0,251 s sous 60 s. 228 observations, une par branche au plus et deux simultanées, sous 30 min par tentative. Réemploi limité au comportement inchangé, seul le harnais test_build.py évolue en 005. | Concurrence favorable sur échantillon, perte d’agent en échec dans la suite |

## Diagnostics

Politique regressions-v1 du plan 005. Pour la comparaison seule, master local b10e1de08fffccfe6e7b0a13e5ac4364c8db96b8, ancêtre commun 8661456772fb0cf324223c83443c0154e36165ee (SHA-256 830244c538ee2cf7ec45225715d6463fe59c8e9b4e9e7ef5278b62f9b1b4cc31), candidat bf0c614 avec travaux locaux (49bb6e62f675df53f9265e9363d106def73c4f4a3b487bc0dc4aad22d08ed5fb). build/pair505/start.json et end.json identiques avant rédaction des rapports et poursuite du registre. 110 empreintes candidat revérifiées, 35 fichiers CI et 75 web. Référence sans ci selon git ls-tree, 75 fichiers web. Dépendances locales partagées. build/pair.py puis build/normalize.py, profils web initialement divergents par fins de ligne, égalité vérifiée après normalisation LF. python -B tools/diagnostics.py --target master avec chaque paire reference et candidate, rapports sous build/pair505. Totaux dans l’ordre new, worsened, unchanged, improved, resolved.

| Outil, méthode et périmètre | Profil SHA-256 | Rapport, code | Erreurs / avertissements | Classes |
|---|---|---|---|---|
| PyCharm 2026.3.2 inspect Project Default ci | 592fa944950d89bf356ce9df767ff8f9904f1e8289ef9fc641016ccfb9efc931 | ide.json 0 | 0 / 0 faibles compris | 0/0/0/0/0 |
| ESLint 10.17.0 web --max-warnings 0 | 54deb8f627f8703a43e95cfe9222aa197791608ec686d04359af61abed11861f | eslint-lf.json 0 | 0 / 0 | 0/0/0/0/0 |
| TypeScript 5.9.3 web --noEmit | e96ae433723c713cf2af2d694405af4fd0faae9e6b7222c76e83f7b59820e074 | tsc-lf.json 0 | 0 / 0 | 0/0/0/0/0 |

Java inchangé. Contrôle intrinsèque strict du runner quick, compilation et Checkstyle 10.26.1, huit XML main/test sur deux copies, 37/18 fichiers racine et 2/1 foundation, 0 erreur et 0 avertissement, code 0. Notification native du lanceur JVM externe. Inspection complémentaire build/validation/jenkins-live-inspect/c505.out, code 0 sur copie partielle selon le reçu 016, liens Markdown absents de la copie et présents dans la cible. Reprise des preuves IDE v404 sur les fichiers inchangés hors inspection CI, dont TSX. Aucune conclusion de réussite des tests déduite des diagnostics.

Revue ciblée après objection de qa_statique sur la couverture IDE. La paire PyCharm est limitée à ci, inventaire de référence vide vérifié indépendamment. Les scripts de 056 ne relèvent pas du produit audité. Les 12 alertes Markdown de la copie partielle portent sur les documents 025, 026 et 029. Pour le test TSX inchangé depuis v404, contrôle complémentaire du connecteur get_file_problems errorsOnly=false dans build/v303-ide.json, 0 diagnostic et empreinte 65751319dd19c742cee99374d940950227b5714054305ee4cb5fcf9bc46af9cf vérifiée. Sept des huit entrées de cet export concordent, init.groovy remplacée par la preuve a414-ide.json et a414-hashes.txt. Le connecteur ne fournit pas de paire IDE TSX distincte ni le profil par fichier. Les comparaisons web portent sur ESLint et TypeScript. Aucun diagnostic contradictoire subsistant dans le périmètre revu.

## Conception et compatibilité

SRP et DIP, la séparation entre Jenkins, courtier, Sandbox et Evidence suit ADR 002. ci/isolation.py:161-163 modifie le schéma du manifeste directement, responsabilité à recentrer dans Evidence lors d’une évolution. OCP et DRY, success_issue est partagé entre la décision et la relecture. L’ordre dans ci/jenkins/Jenkinsfile:19 et ci/runner/probe.py:12 mérite une assertion de parité. LSP et ISP, requêtes par étape bornées et une seule implémentation effective, sans hiérarchie interchangeable. KISS et YAGNI, la complexité de reprise répond aux interruptions, aucune abstraction supplémentaire recommandée.

Le mode build par défaut nécessite le courtier. Retour metadata documenté dans ci/README.md:151-155,180. Mise à niveau sur volumes historiques non testée. Hors critères, vérifier cette migration et la parité des étapes. Réserve sur le dernier état observé à l’échéance dans ci/test_build.py:516-522, aucune réussite tardive attestée. Surveiller attente par branche, saturation, reprises, erreurs de publication et ressources orphelines. Décision d’intégration réservée à l’équipe.

## Missions et indépendance

[Registre](../../cycles/005/missions.json) contrôlé par python tools/workflow.py --missions avant chaque lancement et avant verdict. v505, story_validation, début 10 h 53 Paris, plafond 25 min. Même révision et matrice pour tous. Identifiants v5 suivis du suffixe qa_ sans préfixe, contextes neufs sans historique, quatre minutes maximum par lecteur. Heures arrondies. Une erreur de sérialisation du registre a été corrigée avant le premier lancement en préservant les quatre missions existantes. Une place indisponible a différé la revue sécurité, relancée après contrôle. Aucune substitution. Les lecteurs utilisent Git et consultent code, rapports et journaux sans écrire. Seul v505 tient le registre de ces passes et rédige les fiches et l’index. Collecte pair505 par le parent avec gel du registre. Modèles, coûts et isolation effective non vérifiables.

| Vague | Missions, heure de Paris | Résultats |
|---|---|---|
| 1 | perimetre et metier 10 h 54–55 | Carte des impacts, inventaire Git et C1–C6. UI non applicable. |
| 2 | regression 10 h 57–58, architecture 10 h 57–58, robustesse 10 h 58–59, securite 10 h 58–59, performance 10 h 58–59 | Conception et compatibilité ci-dessus. C4 bloquant. Hors critères, étendre les témoins aux paquets et au journal du courtier. Aucune fuite constatée. |
| 3 | couverture 10 h 59–11 h 00 | Cas de lecture concurrente manquant, C5 et échéance exacte en réserve. |
| 4 | statique 11 h 00–01, execution et nonfunctional 11 h 01–02 | Comparaisons et objection IDE examinées ci-dessus. 80/81 sans ignoré, 100 tests Java par copie, Flyway confirmé, nombre Vitest et cache inconnus. CI-2 favorable sur les refus, CI-3 incomplet. |
| 5 | Sans objet | Aucune correction. |
| 6 | trace et governance 11 h 02–03 | B14 distinct des causes 003 et 004. Les trois comparaisons et le complément TSX sont corroborés. Mandats conformes, reprise explicite, auteurs et lecteurs distincts, aucune exposition constatée. |
| 6 | synthese 11 h 03–04 | NO GO confirmé après vérification Git et registre. Deux motifs bloquants, défaillance de publication démontrée et suite rouge. Aucun lien causal affirmé. |

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B14](B14.md) | P1 | À corriger | story_realisation | Aucune | Publier sous lecture concurrente et valider la perte d’agent dans la suite commune |

Une seule correction démontrée. La suite rouge reste un contrôle de fin obligatoire de cette fiche et des tâches existantes. Revoir humainement la concurrence et rechercher la trace primaire du courtier. En cas de cause distincte confirmée, la signaler séparément.

Reprise possible sur mandat explicite avec `$validation-workflow-fr story 026 avec corrections fiche docs/stories/026/validation/20261224-1104-bf0c614/B14.md`. Aucune reprise lancée.

## Conversion en tâches

v5planification, qa_planification en contexte neuf, 11 h 05–06. Contrôle préliminaire Next 017. Seul prompt créé, aucun exemple HTTP applicable. Aucun changement de produit ni de tâche existante.

| Constat | Tâche | Priorité | Décision | Dépendances |
|---|---|---|---|---|
| B14 | 017 | P1 | Création | Aucune |
| B13 | 016 | P1 | Réemploi, contrôle ciblé favorable | Aucune |
| B12 | 015 | P2 | Réemploi, contrôle ciblé favorable | Aucune |

Les trois tâches disponibles sont attribuées à story_realisation avec relecture qa_robustesse. Le plan classe 016 puis 017 puis 015 par priorité et numéro. Sélectionner explicitement 017 en premier pour traiter le blocage Windows avant la revalidation commune. Les tâches 015 et 016 ne justifient aucune nouvelle correction sur ces preuves.

Contrôle strict par python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/026/validation/20261224-1104-bf0c614/index.md --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 026, codes 0. Profils et liens vérifiés. Prochain numéro 018. Fin de l’audit vers 11 h 07 après environ 14 minutes. Aucun nouveau cycle.

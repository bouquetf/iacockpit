# Story 027 — Validation du 25 décembre 2026 — NO GO

[Story](../../story.md) · [Plan](../../cycles/003/plan.json) · [Qualité](../../cycles/003/qualite.md) · [Seuils](../../cycles/003/non-fonctionnel.md) · [Suivi](../../cycles/003/suivi.md) · [Registre](../../cycles/003/missions.json) · [Audit précédent](../2026-12-25-0148-97325e7/index.md)

Le rejeu après perte d'agent réussit. Les deux paquets isolés restent bloqués sans revue, conformément au contrat. Pour décider sur le même build, il manque la vérification humaine du paquet exact, la comparaison complète sur combinaison et la revue authentifiée. La comparaison locale des diagnostics reste également en attente. Aucun déploiement, nouvelle boucle ou correction.

## Périmètre

Audit unique v3 depuis `.worktrees/027`, branche `story/027-evidence`, base, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. `git diff` et comparaison depuis la base concordent sur 18 modifications (+2252, -176), sans suppression de fichier ni renommage. Au départ, 64 documents de story hors suivi (décisions, tâches, cycles et audits). Aucun changement étranger repéré.

- ci/source.py:23, registry.py:13-74,124, client.py:11, jenkins/init.groovy:74 et snapshot.py:151 préparent admission, migration SQLite et combinaison.
- ci/jenkins/Jenkinsfile:75, broker.py:200-247, evidence.py:530,687, isolation.py:232 et runner/probe.py orchestrent passages et contrôles. Six suites CI, ci/README.md et docs/guides/workflow.md accompagnent le changement.
- Inclure impérativement les huit ajouts non suivis sous ci/ dans tout futur candidat. promotion.py et review.py portent la décision, qualify_probe.py et qualification_metrics.py les sondes, runner/browser.config.cjs, runner/browser.py, runner/release.test.ts et runner/reporter.cjs le navigateur. L'import de runner/browser.py est requis dès evidence.py:17. Pas de modification REST, migration métier ni nouvel exemple HTTP.

SHA-256 des 26 fichiers CI et guide `1a9673c164c31a9cf2e9767fdc28d54a6eccc5c49cbc3ceec00fd1c212d2138b`, recalculé selon le reçu (chemins triés, NUL et digest binaire). Il identifie l'outillage local. Les SHA synthétiques ci-dessous identifient les applications témoins.

## Critères et couverture

Les renvois au code sont relatifs à ci/. Les tests indiquent des assertions relues. La campagne et ses limites sont détaillées dans le [reçu](../../cycles/003/task-003.md).

| Critère | Action et résultat attendu | Preuve et portée |
|---|---|---|
| C1 | Confronter l'identité Jenkins au manifeste et refuser un autre build vert | promotion.py:52-66, test_broker.py:1392,1861-1877. Contrôles simulés, décision réelle incomplète B05. |
| C2 | Tester les deux pointes figées, afficher le SHA testé et les parents en divergence, bloquer le conflit | snapshot.py:151-189, evidence.py:642-650, test_broker.py:580-592,809-838. Trois échecs sur combinaison seule. Pas de parents fictifs en avance rapide. |
| C3 | Sur le paquet exact, refuser un parcours manquant, un budget dépassé ou une inspection incomplète | runner/browser.py:119-137, test_runner.py:148-195. Automatisation favorable, qualification humaine B03 et inspections en attente. |
| C4 | Relier commande, critère, résultat, rapport, empreintes, versions et durée, bloquer la substitution | evidence.py:358-409, promotion.py:100-145, test_broker.py:1392,1833-1850. Le contrôle historique ne garantit pas la validité présente des pointes. |
| C5 | Relire après échec et correction à 80 et 120 colonnes, distinguer FAIL, BLOCKED et exemptions | evidence.py:624-661,692-695, review.py:118-124, test_broker.py:1413,1852-1881. Rejeu réel de perte d'agent, consultation humaine du paquet à faire. |
| C6 | Obtenir trois refus séparés de cycle, dépendance interdite et accès direct et exiger les inspections | promotion.py:69-87, test_broker.py:1883-1939. Refus observés, inspections partielles. |
| C7 | Sans hook ni SonarQube, refuser alerte faible nouvelle et aggravation, accepter déplacement exact | review.py:132-148, test_broker.py:1940-1984. Classement des témoins vérifié, décision complète sur combinaison B04 et comparaison locale D01 manquantes. |

Avis qa_couverture. Le scénario UI enchaîné peut masquer des contrôles après un premier échec. Isoler les assertions sur brouillon et focus et compléter le refus d'une revue réelle permutée entre deux builds avec la relecture hors ligne (ci/test_broker.py:1780-1881 simule Jenkins et les avis). Vérifier que seule la combinaison présente l'alerte faible et que la décision réelle la refuse. Le cas conditionnel de ci/test_broker.py:126 ne permet pas de déduire un saut dans les compteurs du reçu.

## Exécutions et mesures

Lecture des preuves du coordinateur, sans relancer suite, IDE, Docker ni navigateur. Toutes les commandes du tableau partent de la racine du worktree. Python 3.13.7, JDK 25, Gradle 9.9.4, Node 22.20.0, npm 10.9.3, PostgreSQL 17 et Jenkins jetables. Les suites ciblées recoupent la suite de 132 tests. Aucun saut signalé, cache hôte non attesté.

| Commande | Code | Résultat et limite |
|---|---|---|
| `python -B -m unittest ci.test_build.BuildTests.test_lost_agent` | 0 | 579,417 s avant reprise du filtrage. Cas réexécuté dans la suite finale. |
| `python -B -m unittest ci.test_broker ci.test_runner` | 0 | 76 tests en 38,812 s |
| `python -B -m unittest ci.test_ci ci.test_broker` | 0 | 103 tests en 139,991 s |
| `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` | 0 | 132 tests en 2464,613 s. Les contrôles B05 y figurent. |
| `python -B -m unittest ci.test_cluster` | 0 | 3 tests en 125,829 s, dont ci/test_cluster.py:241. Nettoyage observé. Preuve complémentaire du coordinateur à 10 h 28 dans le suivi. |
| `python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --concurrency` | 0 | [Concurrence](../../cycles/003/mesures.md) avec navigateur, avant dernier filtrage des exceptions. |
| Même commande en remplaçant l'option par `--copies 2` puis `--boundaries` | 0 et 0 | [Deux copies et trois refus](../../cycles/003/qualification.md) après reprise. |
| `python -B tools/workflow.py` et `git diff --check` | 0 | 19 skills, 37 profils. Avis Git LF vers CRLF sur ci/evidence.py et ci/test_build.py, hors diagnostics produit. |

| Seuil | Résultats individuels en ms sauf mention contraire | Décision |
|---|---|---|
| N1 | Deux copies sans fuite de marqueur ni ressource résiduelle. Perte d'agent package BLOCKED 4839 ms, deux reprises, parent et nettoyage contrôlés, rejeu 116 s. | Favorable sur ces essais. Attestation finale de la même installation manquante. |
| N2 | Cycle 29986 et dépendance interdite 48403 en combined-quick, passerelle 29513 en combined-java. | Trois refus après six phases source vertes. Le quatrième refus de promotion reste à démontrer. |
| N3 | Navigateur 44887 et 46475, écart 1588. Collecte 80 et 73. Jenkins 310260 et 323932, écart 13672. | Automatisation favorable. Deux copies distinctes sur la même installation. Contrôles humains bloqués. |
| N4 | Détection depuis Git 62, 87 et 48 (<60000), collecte 85, 35 et 36. Cumul des phases 296102, 179021, 165677. Jenkins 338157, 215060 et 186914 (<1800000). Pic un par branche, deux en tout, redémarrage de l'observateur. | Seuils observés. Zéro résidu et marqueur. Ne pas extrapoler à une autre tentative ou aux intervalles non mesurés. |

Runner plafonné à 4 CPU, 8 Gio et 10 Gio temporaires selon le suivi. Pic calculé à 4,02 CPU sur une série de 58 relevés espacés de 3,06 s au maximum. Lectures décalées et arrondies. Aucune conclusion sur la saturation en continu. Relever cpu.stat et les observations hôte pendant la session indépendante, avec la durée cumulée après reprise.

## Parcours et accessibilité

Les deux avis UI rapprochent l'inventaire de ci/runner/browser.py:15-69,119-137 de la [qualification](../../cycles/003/qualification.md). Chromium isolé, Playwright 1.66.1, axe et adaptateur 4.14.1. Sur chacun des builds main/1 et main/2, 47 cas et 14 contrôles axe, zéro violation, analyse incomplète ou trace manquante selon la synthèse. Combinaison `e445f212908901edbd2234129026b64eac558bbc`, parents cible `f80abb00aab7bd34c22bb785c590cb5ef096f7cc` et source `fee7c8e261437935625e16e2b90c042743703769`. Paquets distincts `83ffbc00e640dbddcb3665f19f7335e180d5550b7c78bed4acdb50fb41697af2` et `8128965a74d1a343e84e3250282e234be0092b88b44f56fc08e460c9170cab85`.

| Écran, état, saisie | Étapes et résultat attendu | Observé et limites |
|---|---|---|
| Projets, clavier et pointeur, 1280, 390 et 320 px et 640 px à échelle 2 | Sélectionner A, modifier, annuler, simuler un 503, conserver la saisie et réessayer. Double clic au pointeur, une révision et retour à Edit Project. | Succès agrégé, ci/runner/release.test.ts:45-117. PATCH retardé. Le focus juste après erreur reste à observer avant toute tabulation. |
| Actions, conflit et liaison, mêmes dimensions | Résoudre un conflit avec le brouillon, lier à B, revenir à A, actualiser et resélectionner. | Succès agrégé, release.test.ts:118-162. Persistance sur stockage jetable après resélection. Restauration automatique non démontrée. Listes vides simulées distinctes des données persistées. |
| Formulaires, alertes et dialogues, clavier seul depuis le chargement, 320 px et zoom natif 200 % | Tab, Maj+Tab, Entrée, Échap et flèches. Mesurer contraste et visibilité du focus, écouter les annonces, vérifier les états transitoires sans survol. | Bloqué, priorité majeure B03. Échelle simulée et interactions fill/selectOption insuffisantes pour prouver zoom et usage tactile. Pas de certification WCAG. |

Le rapporteur conserve les séquences expurgées et empreintes, les traces brutes restent temporaires (ci/runner/reporter.cjs:1,35-37). Pas de results.json ni html/index.html communiqués. Aucune nouvelle page de consultation. Le script validate-ui.ps1 reconstruit localement et ne qualifie pas le paquet exact. Les installations sont fermées. La [procédure humaine](../../cycles/003/validation-manuelle.md) prévoit 30 minutes pour les archives seules. Une session graphique isolée servant les mêmes octets reste à fournir.

## Conception et compatibilité

- S et D. La source lit les pointes, le registre fige la paire, le client transmet, Jenkins orchestre et le courtier contrôle la session. promotion.py:100-163 délègue le classement à review.py:110-148 et tools.diagnostics. Éviter d'étendre l'import réciproque local à la CLI evidence.py:664-690 et promotion.py:14.
- O et L. Modes explicites dans snapshot.py:151-185. v1/v2 consultables, promotion 026 refusée (test_broker.py:1624-1640,1999-2014). Renforcer avec des archives 026 authentiques. Tester la concordance des étapes entre runner/probe.py:12 et jenkins/Jenkinsfile:22-25.
- I, KISS, YAGNI. Consultation, canevas et décision séparés. Validation du rapport navigateur dissociée de Docker (runner/browser.py:86-139). Les contrôles répondent aux sept critères, sans abstraction spéculative identifiée.
- DRY. Minimum de quatre tests de frontière répété dans isolation.py:213 et promotion.py:82. Risque secondaire de divergence. Partager le seuil en conservant les deux validations et les tests indépendants à trois et quatre cas.
- Compatibilité. Drainer et mettre à niveau simultanément contrôleur, courtier et observateur (ci/README.md:156). 026 refusé par le courtier 027 (broker.py:45-63). Aligner l'ADR 002:15 avec l'ajout de la cible et de son SHA dans la clé (registry.py:82). Sans cible, rescanner le même SHA ne crée pas de tentative 027 après migration. Documenter et tester le retry explicite d'un parent 026 à SHA constant. Ce sont des suggestions de livraison hors corrections requises.
- Reprise et sécurité. registry.py:82-94,124-179, client.py:83-98 et evidence.py:556-609 préservent l'admission et la reprise. Renforcer le scénario de POST sans réponse avec observations concurrentes et double échec de nettoyage. Vérifier BLOCKED sans paquet promu. Réseau interne et paquet vérifié (runner/browser.py:140-184), contrôle du reçu et des pointes (promotion.py:52-67,94-146). Aucun contournement confirmé. L'origine de l'accord et la véracité des mesures dépendent du canal indépendant (ci/README.md:232). Exiger les originaux et le condensat approuvé.
- Performance. client.py:72-79,106-126 et registry.py:172-179. Estimation de 1 + J requêtes pour J jobs par rapprochement, mémoire proportionnelle à la file et aux builds. Surveiller volumes et délais Jenkins, mémoire, durée de fusion, collecte et BLOCKED par étape. snapshot.py:35-58,160-189 limite l'extraction après merge-tree. Examiner la borne de sortie de ce processus et la pagination de l'historique à plus fort volume. Aucun dépassement de délai observé sur les trois demandes.

## Diagnostics statiques

Politique `regressions-v1` du plan 003. Référence et travail local au même HEAD. Avant publication, `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` (0) a retourné les empreintes `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` et `c230187ae5ed27d7807f310b9f37a46fbb981fc1f03c3f7737482a9f0cb1b4b7`. Les documents locaux affectent cette seconde valeur, à renouveler après stabilisation. Ces identifiants ne peuvent être attribués rétroactivement aux exports.

Ordre des compteurs erreurs/avertissements/faibles. Classes new/worsened/unchanged/improved/resolved. Chaque ? est inconnu. Les passages quick, java et build réussis sur témoins ne prouvent pas les classes sur les 26 fichiers. Les mesures de prévol du cycle 002 précèdent les changements de CI.

| Outil et méthode, périmètre | Code référence / local | Compteurs référence → local | Classes | Statut |
|---|---|---|---|---|
| JDK 25 Gradle 9.9.4 compileJava et compileTestJava | ? / ? | ?/?/? → ?/?/? | ?/?/?/?/? | Paire absente |
| Checkstyle 10.26.1 checkstyleMain et checkstyleTest XML | ? / ? | ?/?/? → ?/?/? | ?/?/?/?/? | Paire absente |
| TypeScript 5.9.3 attendu, npm run check sous web/ | ? / ? | ?/?/? → ?/?/? | ?/?/?/?/? | Paire absente. Inclure release.test.ts hors projet web. |
| ESLint 10.17.0, npm run lint sous web/ | ? / ? | ?/?/? → ?/?/? | ?/?/?/?/? | Seuil nul, paire absente |
| JetBrains IU-263.9005.84 Project Default temurin-25, inspect.bat -d ci -v2 sur copies séparées | 0 / 0 | 14/27/95 → 26/48/186 + 1 grammatical | ?/?/?/?/? | Périmètre partiel, pending |

[Inspections du coordinateur](../../cycles/003/task-003.md) vers 10 h 17-19. Référence git archive HEAD, copie avec les 26 fichiers, caches séparés. Les 126 ajouts et un retrait par rapprochement exploratoire ne sont pas un classement de politique. Examiner les 12 erreurs supplémentaires SqlResolveInspection de registry.py, test_ci.py et test_broker.py et Grazie sur release.test.ts:81. Confirmer SDK, plugins, indexation et couverture indirecte. Aucune paire normalisée complète pour validation_summary.py. Comparaison toujours impossible après collecte et revue, D01 limitée à la collecte ou revue, sans correction sur les signaux non classés.

[Témoins B04](../../cycles/003/diagnostics-temoins.md) sur signals uniquement, trois builds verts avant le dernier filtrage du courtier. Empreintes du profil, du manifeste, des rapports et SHA détaillés dans le relevé. Classes IntelliJ build 1 `1/0/1/0/0` (faible PyShadowingNamesInspection), ESLint build 2 `0/0/1/0/0` (déplacement), ESLint build 3 `0/1/0/0/0` (warning vers error). Ces injections volontaires sans navigateur vérifient le classement, aucune décision de promotion exhaustive.

Avis qa_statique. build.gradle.kts:112,123 et web/package.json:9,13 définissent compilation, Checkstyle, tsc --noEmit et lint au seuil zéro. Codes des comparaisons complètes, empreintes des configurations effectivement exécutées et classes inconnus. Aucun écart linguistique relevé au sondage des lignes de code, commentaires et tests ajoutés ou modifiés, y compris les huit ajouts CI. Aucun commit.

## Reçu v3

25 décembre, heures locales par lot. Registre v3- suivi du nom sans qa_, suffixe 4 pour les deux reprises UI. Profils nommés, contextes neufs hors reprises, au plus deux lecteurs simultanés en plus de v3. Durée déclarée maximale de cinq minutes par mission de lecture et 22 minutes pour v3. Modèles et coûts individuels non exposés. Tous les lecteurs ont travaillé sur la révision indiquée, avec Git et lectures locales. Aucune exécution dynamique de leur part.

| Période | Rôles qa_ | Objectifs et résultats |
|---|---|---|
| 10 h 22-24 | perimetre, metier | Carte, empreinte et matrice C1-C7 |
| 10 h 24-28 | navigation, accessibilite, regression, architecture, robustesse, securite, performance | Scénarios UI, contrats, conception, reprise, confidentialité et charge. Aucun nouveau blocage démontré. |
| 10 h 28-29 | couverture | Assertions manquantes sur état transitoire et décision réelle |
| 10 h 29-32 | statique, execution, nonfunctional et reprise UI | Revue des essais antérieurs et seuils, aucune nouvelle suite ou inspection dans ces missions |
| 10 h 32-34 | trace, governance et synthese | Contrôle indépendant des preuves et des mandats, avis ci-dessous |

Le registre a été vérifié avec `python -B tools/workflow.py --missions docs/stories/027/cycles/003/missions.json`. Une erreur de structure au premier ajout a été rectifiée avant la première délégation. Aucune modification produit observée durant l'audit. v3 rédige le registre, l'index et les fiches. Pas de vague 5 en audit.

Horaires individuels approximatifs, début et fin à la minute, préfixe v3- omis. Les deux emplacements disponibles ont été occupés selon les fins de mission, jamais plus de deux lecteurs actifs. Contrôle du registre avant chaque lancement ou lot avec identifiants déjà inscrits, heures de sortie locales.

| Contrôle valide | Missions et fenêtres |
|---|---|
| 10 h 22 après rectification | perimetre 10 h 22-23, metier 10 h 22-24 |
| 10 h 24 min 00 | navigation et accessibilite 10 h 24-24 |
| 10 h 24 min 33 | regression et architecture 10 h 24-26 |
| 10 h 25 min 33 | robustesse et securite 10 h 26-27 |
| 10 h 26 min 51 | performance 10 h 27-28 |
| 10 h 28 min 19 | couverture 10 h 28-29 |
| 10 h 29 min 15 | statique 10 h 29-30 |
| 10 h 30 min 07 | execution 10 h 30-31 |
| 10 h 31 min 02 | navigation4 et accessibilite4 10 h 31-31, nonfunctional 10 h 31-32 |
| 10 h 31 min 53 | trace et governance 10 h 32-33 |
| 10 h 32 min 40 et 46 | synthese 10 h 33-34 |

Les temps par minute sont arrondis, les missions commencées et terminées dans la même minute ont duré moins d'une minute. Les limites de concurrence et d'accès sont déclaratives, sans télémétrie indépendante.

## Avis indépendants

- qa_execution confirme les résultats sur reçus, sans accès indépendant aux rapports bruts ou aux caches. qa_navigation et qa_accessibilite confirment les compteurs et le blocage de la vérification humaine. La consultation finale des deux tentatives à 80 et 120 colonnes reste à attester par le relecteur.
- qa_nonfunctional recommande NO GO. N1 incomplet sur les substitutions exhaustives et la lecture de toutes les tentatives après nettoyage, N2 trois refus réels sur quatre, N3 partiel et N4 conforme aux seuls seuils observés. Conserver ces limites lors de la revue B03/B05.
- qa_trace recommande NO GO avec blocage externe. Empreinte concordante, C2 vérifié sur témoins, C1 et C4 partiels. Les quatre causes persistent depuis les cycles 001 et 002. Les URL Jenkins expirées excluent une authentification rétroactive.
- qa_governance ne relève aucune action hors mandat. Auteurs et relecteurs distincts, reprise ciblée a3b consommée. Sa réserve sur la traçabilité des heures et des contrôles du registre est documentée dans le reçu ci-dessus. Aucune certification indépendante des coûts ou appels externes.
- qa_synthese conclut NO GO avec blocage externe, décision retenue après contrôle de la révision, du registre et de l'empreinte. Les quatre contrôles obligatoires ci-dessous restent ouverts. Aucune réouverture des autres causes. Maintenir 003 ouverte et 004 suspendue.

## Rapprochement des audits

- B01 et B02 clos au cycle 002. Aucun indice de récidive. G01 documente une intervention hors mandat du cycle 002. Le [suivi](../../cycles/003/suivi.md) consigne le nouveau mandat, qui réserve Docker et navigateur au coordinateur. Le registre ne prouve pas une isolation technique.
- [R01](../2026-12-25-0148-97325e7/R01.md) résolu sur les sorties publiques. ci/test_build.py:419 et ci/broker.py:232,242. Résumé exact à 80 et 120 colonnes, `package BLOCKED 4839 ms runner or admission unavailable`, nettoyage, parent et rejeu vérifiés. Garder les journaux de tests privés, ci/test_build.py:448 imprime encore un dictionnaire avec type interne. Aucune fuite de secret constatée. Hors livrable public, suggestion préventive de filtrage par public_reason et de capture des deux flux avec un marqueur fictif avant toute diffusion de journaux privés.
- [B06](../2026-12-25-0148-97325e7/B06.md) confirmé puis résolu sur registre jetable. ci/registry.py:13-74 et ci/test_ci.py:260-298 contrôlent le refus avant migration, la conservation du dossier vide ou du brouillon, le rejet des contenus inattendus, deux redémarrages et une admission simulée 027 après intervention explicite.
- [R02](../2026-12-25-0148-97325e7/R02.md) confirmé puis résolu. ci/qualify_probe.py:135-138 et ci/test_broker.py:441-445. Motifs filtrés sur les deux passages, remplacement refusé à la lecture, compteurs navigateur préservés.
- B03, B04 et B05 restent ouverts malgré les mesures et les essais ciblés. D01 reste distinct de la revue de la combinaison.

## Fiches ouvertes

- Blocage externe : oui
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | Aucun | Attester le parcours humain et les mesures sur le paquet |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | Aucun | Prouver la décision sur comparaison complète |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md) | Authentifier la revue et la décision du même build |
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | [B05](B05.md) | Collecter les comparaisons locales exhaustives |

## Conversion et reprise

Contrôle initial de validation-tasks-fr à 10 h 34, code 0. Le prochain numéro libre est 005. Aucun doublon créé, aucune tâche close ou lancée pendant cette conversion.

| Tâche réemployée | Fiches | Après | Responsable et relecture |
|---|---|---|---|
| 003 | B03 et B04, puis B05 | 002 terminée | story_realisation et qa_nonfunctional |
| 004 | D01, collecte ou revue uniquement | 003 | fix_outillage et qa_statique |

003 est la première selon le graphe. Le blocage externe reste actif. La reprise ciblée a déjà été consommée. Avant toute nouvelle exécution, prévoir une installation jetable avec paquet et session graphique disponibles, revue indépendante et mandat explicite. Une commande de reprise ciblée possible après autorisation est `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-25-1034-97325e7/B03.md`. Aucune correction automatique sur un contrôle bloqué.

v3-planification, registre validé à 10 h 34 min 20, mission de 10 h 34 à 10 h 36. Seuls les prompts 003 et 004 ont été actualisés. Aucune modification du plan figé dont les empreintes des prompts datent du début de cycle.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-25-1034-97325e7/index.md --strict`, `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` et le contrôle du registre retournent 0. Profils et 70 liens des sept documents vérifiés. État de fin à 10 h 36, index Git vide, empreinte des 26 fichiers inchangée. Mission v3 de 10 h 22 à 10 h 36. Aucune publication.

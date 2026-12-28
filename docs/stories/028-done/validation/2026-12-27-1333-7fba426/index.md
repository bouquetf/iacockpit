# Validation de la story 028 UI — NO GO

27 décembre 2026 à 13 h 33 CET. Audit entier sur story/028 dans .worktrees/028. HEAD, base et merge-base 7fba4269527ac24a3320c2a5803f69e3cb930b2f. Aucun changement indexé ni commit intermédiaire. [Story](../../story.md), [plan](../../cycles/001/plan.json), [contrôles](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md) et [référentiel](../../../../specification/exigences-non-fonctionnelles.md).

Le service relaie des erreurs brutes et hérite des paramètres du client Docker. Les deux marqueurs étaient fictifs. Aucune exposition réelle de secret constatée. La liaison automatique avec une qualification Jenkins complète reste à prouver. Première édition, sans résolution antérieure à reprendre.

- Cause stable : test.docker.raw-stderr
- Cause stable : test.docker.proxy-inheritance
- Cause stable : test.jenkins.automatic-handoff-unverified

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | à corriger | story_realisation | — | Expurger stderr |
| [B02](B02.md) | P1 | à corriger | story_realisation | — | Isoler la configuration Docker |
| [B03](B03.md) | P1 | contrôle bloqué | story_realisation | [B01](B01.md), [B02](B02.md) | Prouver la bascule réelle |

## Périmètre et méthode

git status --short --untracked-files=all, git diff --cached, git diff et git diff 7fba426. Cinq fichiers suivis de ci modifiés (+72/−14). README, CLI, evidence, service, test_broker. Neuf nouveaux fichiers ci pour le journal, Docker, suivi, proxy, sondes et tests, deux classes Java TestDeployment et TestDeploymentTest. Documents de préparation, tâches et cycle non suivis. Aucun diff étranger identifié. 124 entrées ci et src conformes au fichier build/demande.json. Le diagnostic porte sur l’état avant rédaction des rapports. Contrat REST et migrations inchangés. Aucun client régénéré. Code et tests en anglais, guide local en français.

[Registre](../../cycles/001/missions.json) contrôlé avant et après revue. story_validation en contexte neuf distinct des auteurs. Délégation imbriquée indisponible par saturation. Passes locales successives selon TOML, sans indépendance entre elles. V1 périmètre et métier, V2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, V3 couverture, V4 statique, exécution, non fonctionnel et deux revues UI, V5 exclue en audit, V6 traçabilité, gouvernance et synthèse. Planification locale après verdict. Deux tâches avec une reprise chacune, 001 terminée, 002 ouverte. Aucune nouvelle reprise. Les relectures indépendantes de sécurité et robustesse restent nécessaires avant clôture. Coûts non exposés. Aucun envoi ni changement de branche. Jenkins existant et instances personnelles intacts.

## Matrice métier et couverture

C1 à C8 suivent l’ordre des cases. D désigne build/retry-probe-docker.log, S build/retry-probe-suite.log.

| Critère et tâche | Attendu et risque | Observation et preuve |
|---|---|---|
| C1 002 | TEST, SHA et rapports sans fusion ni mise à jour personnelle | D et ci/probe_dashboard.cjs, deux sentinelles visibles depuis Reports puis Open TEST. TestDeployment.java:13–41 conditionné par les variables TEST. Pas de mutation Git dans cette chaîne. |
| C2 002 | Mécanisme hors CI initié par Jenkins | D, réseau privé et volumes séparés. Contrôleur témoin sans réseau, B03. B02 affecte l’isolation. |
| C3 001/002 | Succès complet automatique, refus incomplet | ci/test_deployment.py:55–77, promotion explicite puis scan avec runtime simulé. Jenkins seul ne suffit pas selon #027. Automatisation réelle après PASS non démontrée, B03. |
| C4 002 | Loopback, données et ports distincts, lien local | D, ports 54987 et 57832, tmpfs, sentinelles main et review, Host et Origin refusés. Confidentialité en échec B01/B02. |
| C5 002 | Santé, version, fumée avant bascule, conserver la version saine | D, trois refus puis contrôle de version et données, ci/probe_deployment.py:166–199. B01 pour l’erreur publique. |
| C6 001/002 | Rejeter le retard et séparer les branches | D et S, tentative supplantée, reprise du même SHA et branche distincte. Deux instances concurrentes, démarrages successifs. |
| C7 001/002 | Vérifier le seul composant quarkus-app et ne pas reconstruire | D, archive réelle SHA-256 9536d4628253fe23ebbd8600a9370d5a46a0ee814fcd48307843cfe20d7a31ef, troncature rejetée. S manifeste altéré. Identité Jenkins réelle B03. |
| C8 001/002 | Rejeu unique, SHA recontrôlé à la bascule | ci/deployment.py:97–115, transaction et tips. S tests recheck_git et superseded_during_smoke, D rejeu identique. Aucun accord de livraison. |

## Traçabilité non fonctionnelle

| Obligations | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C1 002 | Clavier, focus, noms. D et contrôles UI ci-dessous réussis. |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1 C5 002 | Erreur textuelle, contraste ≥ 4,5 et axe. Health check failed visible. #161616 sur blanc environ 18:1, liens #003dab environ 9:1. Limites axe ci-dessous. |
| NFR-E-001 NFR-E-007 | C1 002 | Ordinateur et parcours automatisé. Suivi sur fixture bureau et deux liens réels étroits dans D. |
| NFR-S-002 NFR-S-004 NFR-S-006 | C2 C4 C5 001/002 | Journal des tentatives et statuts corrélés, données synthétiques, marqueur HTTP absent. Sortie Docker non maîtrisée et proxy hérité, B01/B02. |
| NFR-R-001 NFR-R-002 NFR-R-003 | C5 C6 C8 001/002 | Interruption, reprise, rejeu et conflit. S, tests recover_after_interruption, serialized_replay et late_success. Version saine conservée dans D. |
| NFR-R-004 NFR-R-005 | C5 001/002 | Refus explicite et nouvelle tentative. S test failed_checks et D, libération vérifiée. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–C8 001/002 | Comparaison, conception et verifyModules ci-dessous. Régressions Location et requêtes brutes couvertes par retry-probe-red* puis green*. Tests manquants sur B01 et B02. |
| NFR-C-002 NFR-C-003 | C2 C6 001/002 | Une exécution par branche, deux au total. S et MonitorTest vérifient les refus de chevauchement sur fixtures. Mesure réelle restante B03. |
| NFR-C-006 NFR-C-007 NFR-C-008 | C1 C3 C7 001/002 | SHA, parents et rapports cohérents exigés. S substitutions rejetées, D consultation après arrêt. Liaison au build réel B03. |
| NFR-C-010 NFR-C-011 | C2 C4 C6 001/002 | D, réseaux et stockage séparés, inventaires vides avant et après. B02 pour configuration héritée. |

NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008 et NFR-W-009 appliquées au processus. Pas de nouvelle obligation ni de défaut antérieur isolé à transférer. E5/E6 sans brouillon ni formulaire modifié. S1/S3/S7 sans modification de droits projet ou de passerelle, tests gateway conservés. Expiration en #029. Délais et performances exploratoires sans seuil bloquant. Lecture complète de l’historique dans dashboard.render et déploiement séquentiel dans le watcher, latence à surveiller. Aucune mesure de charge sur un service partagé.

## Revue de conception et diagnostics

SOLID. Le journal délègue à cinq opérations de Runtime substituées en tests. Métier distinct de Docker, service responsable du déclenchement. La réutilisation du client de sonde hors de son contexte transmet sa configuration et ses flux au service (B01, B02). DRY. Décision unique dans promotion.decision, vérifications répétées à la bascule justifiées. KISS. Index unique ACTIVE et état STARTING pour la reprise sous verrou. YAGNI. Un composant livré, pas de gestion spéculative d’autres paquets. Pas de cycle Java détecté. Imports Python différés dans service et evidence.

Politique errors-v1 du cycle 001. Base extraite par git archive sous build/a028/base et candidat local. Empreintes respectives 636881202dca2e56c6a97dae4642e40a1d65dece8972aa595e619665c306fcaa et f9d193544e2d3aca5ffbf9e392e97cc8844659349b9c3069779cdd684ceb61ef. Commande python -B tools/validation_summary.py --target 7fba4269527ac24a3320c2a5803f69e3cb930b2f --policy errors-v1 avec quatre paires --reports build/a028/{outil}-reference.json build/a028/{outil}-candidate.json dans l’ordre suivant. Code 0, pass, continue, 4 appels et 0 pending, full et promotion faux. Voir build/a028/summary.json et ses quatre rapports. Profils identiques par paire. Aucun worsened, unchanged, improved ou resolved.

| Outil et profil | Contrôle base/candidat | Code | Erreurs et avertissements |
|---|---|---|---|
| javac Temurin 25.0.5.1, Gradle 9.9.4 build.gradle.kts | compileJava compileTestJava tous modules | 0/0 | 0 erreur. 28 nouveaux avertissements classfile Vert.x 4.5.36 rattachés à TestDeployment, build/runtime-gradle-2.log, compilation ensuite à jour. |
| checkstyle 10.26.1 config/checkstyle/checkstyle.xml | checkstyleMain checkstyleTest, 4 XML par côté, 68 puis 70 fichiers | 0/0 | 0/0 |
| typescript 5.9.3 web/tsconfig.json | web npm.cmd run check | 0/0 | 0/0 |
| eslint 10.17.0 web/eslint.config.js | web npm.cmd run lint | 0/0 | 0/0 |
| JetBrains Project Default | recommandé, non mesuré | inconnu | inconnus, faibles compris |

## Exécutions et UI

Depuis la racine sauf précision. Les refus initiaux du bac à sable pour cache, création de processus et fichiers temporaires ont été levés pour ces contrôles. Les avertissements d’accès natif Gradle et de partage JVM viennent de l’environnement.

- .\gradlew.bat build --continue --warning-mode all, code 0, build/a028-full.log. 10 tâches exécutées, 16 à jour. 18 XML et 141 tests réussis sans omission. Build web, vérification modules et paquet inclus. Vérification du contrat par lecture et tests web, aucun changement OpenAPI.
- Node 24.22.1, npm.cmd --prefix web test, code 0, 80/80, build/a028-vitest.log. check et lint dans build/a028-*.log. Base dans build/a028/base-*.log.
- Python 3.13.7, python -B -m unittest ci.test_ci.MonitorTest ci.test_runner ci.test_python_checks ci.test_build.ModuleReportTests ci.test_build.RunnerSamplingTests ci.test_build.QualificationSamplingTests ci.test_build.BatchTests, code 0, 58/58, build/a028-extra-granted.log. Suites Jenkins réelles non exécutées ici, B03.
- Preuves réutilisées, codes numériques non consignés. S python -B -m unittest ci.test_deployment ci.test_broker 92 OK, ci.test_deployment_runtime 7 OK, node --test ci/proxy.test.cjs 3 OK, build/retry-probe-green-*.log. D python -B -m ci.probe_deployment 1 OK en 73,663 s. Reçus et dépôt synthétiques, déploiement Docker réel.
- powershell.exe -NoProfile -File build/a028/validate-ui.ps1, copie de web/scripts avec seule surcharge réseau 10.232.28.0/28 libre. Code 0, 44/44 Chromium sans omission, instabilité ni remplacement visuel. build/validation/iac-ui-5306c5d2ba3f/results.json, html/index.html et 44 traces. Six pièces axe empty ×2 simulées, details, link, refused, linked sans violation ni résultat incomplet. Stockage réel jetable pour éditions et persistance, nettoyage confirmé dans build/a028-ui.log.
- D, Chromium 320×800, Tab puis Entrée sur Reports for attempt et Open TEST. Focus vérifié, Build PASS, bandeau, SHA et sentinelle par branche. Aucun débordement ni violation axe, résultats incomplets non exportés par cette sonde. Aucun constat de conformité globale.
- node build/a028/screens.cjs, code 0, Chromium 161.0.8219.4, Playwright 1.66.1, axe 4.14.1, 1280 et 390 × 844. Rendu réel de dashboard.render sur données simulées, réseau intercepté. Vide, attente, refus, actif et détails. Tab vers les rapports, contour 3 px, clic, message de refus puis Tab et Entrée vers All attempts. 14 analyses sans violation ni indéterminé, build/a028/screens-live.log. Zoom natif et lecteur d’écran exploratoires non mesurés.

## Gouvernance et suite

Contrôle missions et workflow story 028, code 0, avertissement de story historique sans correspondance NFR automatique compensé par la matrice. Git diff --check propre avant rédaction. Rapports, prompts correctifs et sorties build uniquement. Relecture indépendante requise avant décision, surveiller les refus, le pic et les inventaires sans sorties sensibles. Ne pas relancer la tâche 002 épuisée dans ce cycle. Reprise éventuelle sur mandat distinct uniquement.

## Conversion des constats

B01 → 003, B02 → 004, B03 → 005. Trois créations sans réemploi. Les deux premières sont disponibles au contrôle des constats, à traiter en série dans le même module, puis 005 après 003 et 004. Première tâche corrective 003. Les numéros restent indépendants des noms de fichiers après clôture. Les causes nouvelles visent la frontière du processus Docker et la preuve de déclenchement de bout en bout. Le prompt général 002 reste intact avec son empreinte figée. Ne pas le relancer automatiquement. Les tests de bascule déjà présents sont réutilisés.

Le profil générique de correction a été refusé par cycle.py:32–39 comme auteur de tâche. Le responsable story_realisation, déjà désigné pour ce runtime sans spécialiste dédié, est repris dans les fiches et les tâches. Relecteurs distincts pour la sécurité et la robustesse. Aucun changement de contrôle ou de profil. Le contrôle strict doit couvrir les trois correspondances et les deux dépendances de 005. Aucune anomalie déclarée résolue.

Commande indicative seulement après mandat et nouveau cadrage, sans déclenchement dans cet audit

```text
$validation-workflow-fr story 028 UI base 7fba426 avec corrections fiche docs/stories/028/validation/2026-12-27-1333-7fba426/B01.md
```

Contrôle final. controle.py --strict code 0, ordre 003 004 005, prochain 006. tools/workflow.py --story 028 code 0 avec avis historique. cycle.py plan 028 liste aussi 002 comme disponible par dépendances, sans tenir compte de la reprise épuisée. Les rapports changent l’empreinte documentaire et ne constituent pas une qualification du prochain commit.

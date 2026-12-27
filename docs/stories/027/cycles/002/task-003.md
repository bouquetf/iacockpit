# 003 ouverte — 97325e7 et travail local

Du 24 décembre 23h58 au 25 décembre 01h38. a3 story_realisation jusque 00h22, i3 qa_increment 00h24–28, r3 qa_nonfunctional 00h30–34. Reprise unique a3b 00h34–41, i3b 00h46–50 et r3b 00h51–56. Contextes distincts, modèles non exposés. Périmètre produit dans ci/ (broker, evidence, isolation, promotion, review, qualify_probe, runner/probe et profil browser, release, reporter, Jenkinsfile, tests broker/build/runner, README) et docs/guides/workflow.md. Aucune modification du client web. Écart de mandat i3 détaillé dans [suivi](suivi.md), interdit le GO. Sonde concurrente écartée. Contrôles Docker finaux effectués en série par le coordinateur.

## Avant et après

R01 reproduit puis filtré à 80 et 120 colonnes sur les deux phases. Les essais exploratoires sur source ont échoué sur contexte axe puis retour de focus après double clic. Les contrôles gardent le vrai retour du focus, retardent la requête pendant le double clic et vérifient un PATCH unique. Risque intermittent du focus à surveiller. i3 et r3 ont relevé des résultats acceptés avec identifiant inconnu, six audits déplacés, contrôles clavier insuffisants et un test de substitution non discriminant. a3b a renforcé inventaire, traçage, tabulation, qualification combinée et contrôle direct. i3b confirme cinq tests ciblés, r3b favorable sous réserves. Les cas 503 simulés ne prouvent pas la panne serveur réelle. Le test gateway.test.ts nécessitant injection de panne reste distinct. Alerte faible et déplacement testés sur exports synthétiques seulement. Zoom natif, lecteur d’écran, revue des inspections et maîtrise de la saturation non attestés. Pas de décision favorable sans revue.

## Essais réels

Coordinateur, Python 3.13.7, JDK 25, Gradle 9.9.4, Playwright 1.66.1, axe 4.14.1. Image iacockpit027-browser:trusted construite avec les seuls fichiers web nécessaires de la référence. Jenkins, PostgreSQL et conteneurs jetables. Commande `$env:CI_BROWSER_IMAGE='sha256:7a30fd4b12e9f2fd789cf9e5b4e18f2943cec1eeef0ac662f4348c8979e2523c'; python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --copies 2`, code 0 après reprise. Deux copies froides synthétiques, SHA combiné b40b161a1029fc296820848dbe08fa9ad2b66a18. Durées Jenkins sous 30 minutes, écart 2547 ms. Revue indépendante absente, BLOCKED vérifié. Aucun SHA de livraison.

```
Reviewed root 97325e7bd8df14c89da8e64073d6458e58071605 target 441f11d1db373942aaa1c20f9d0e4de188b7816a source 131372b132b4ef3773c4ecf6bb5f1ae03c80df2d
UI a6aedca09c2be15b782c663d2ffa084a5a3f18078c463d577474ee4d812de382 51752 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
Copy 3cb91f07b8f941e882f3a047c1e99efc {'jenkinsMs': 362537, 'collectionMs': 83, 'admissionMs': 73, 'source_quickMs': 59259, 'source_javaMs': 36394, 'source_webMs': 4526, 'source_contractMs': 16804, 'source_buildMs': 10419, 'source_packageMs': 4223, 'combined_quickMs': 59142, 'combined_javaMs': 34283, 'combined_webMs': 4215, 'combined_contractMs': 16198, 'combined_buildMs': 10221, 'combined_packageMs': 57832} residual resources 0, leaked token markers 0
UI 06a512b5c964a8e066aedd026dfd666e03e87caa8fa7d55ead8c75c364364803 47860 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
Copy adff7bb59908432eba3023645e865dd7 {'jenkinsMs': 359990, 'collectionMs': 73, 'admissionMs': 35, 'source_quickMs': 57351, 'source_javaMs': 34904, 'source_webMs': 5198, 'source_contractMs': 17080, 'source_buildMs': 10568, 'source_packageMs': 3989, 'combined_quickMs': 60563, 'combined_javaMs': 35942, 'combined_webMs': 4197, 'combined_contractMs': 14787, 'combined_buildMs': 8769, 'combined_packageMs': 54145} residual resources 0, leaked token markers 0
```

Même commande avec --boundaries au lieu de --copies 2, reprise isolée du 25 décembre 01h28, code 0. Sources acceptées puis combinaisons refusées.

```
agent2 6a44e7b81e49499ca9861293da50482e combined-quick FAIL 28471 module dependency cycle
Batch complete: 1 attempts in 162.0s
agent2 3af6d965bfc043f1a3ff3c0e8467cb6f combined-quick FAIL 46355 forbidden module dependency
Batch complete: 1 attempts in 186.3s
agent2 5203147d8a7e4f1bb3899f0cd199f070 combined-java FAIL 29043 gateway boundary violation
Batch complete: 1 attempts in 220.6s
```

`python -B -m unittest ci.test_cluster` code 0, 3 tests en 141,055 s. `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` code 1, 123 tests en 2035,560 s dont un échec test_lost_agent. ci/test_build.py:498 attend le motif runner or admission unavailable suivi du nom CalledProcessError. ci/evidence.py:633 retire le suffixe même légitime. Verdict BLOCKED correct, ne jamais réexposer les motifs arbitraires. La fin du scénario de reprise reste non vérifiée. `python -B tools/workflow.py` et git diff --check codes 0. Trois admissions, pic deux, un par branche, sans navigateur pour cette mesure.

```
409feffa7b554344922e976bebc2cba9 admission delay (ms) 105
dba1bc55482a479e8635be71c002f318 admission delay (ms) 106
409feffa7b554344922e976bebc2cba9 admission delay (ms) 105
dba1bc55482a479e8635be71c002f318 admission delay (ms) 106
e34f97de020047dd9b4aaced04598e6a admission delay (ms) 67
Batch complete: 3 attempts in 246.6s
409feffa7b554344922e976bebc2cba9 verification (ms) 101
dba1bc55482a479e8635be71c002f318 verification (ms) 51
e34f97de020047dd9b4aaced04598e6a verification (ms) 54
Targeted Jenkins intervals [{'job': 'main', 'agent': 'agent1', 'start_ms': 1798157925645, 'end_ms': 1798158171424, 'duration_ms': 246429}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798157925645, 'end_ms': 1798158048565, 'duration_ms': 123563}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798158048735, 'end_ms': 1798158166162, 'duration_ms': 117575}]
```

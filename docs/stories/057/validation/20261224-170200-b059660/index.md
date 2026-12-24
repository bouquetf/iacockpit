# Story 057 du 24 décembre 2026 à 17 h 02 — GO avec réserves

[Story](../../story.md) · [Plan 006](../../cycles/006/plan.json) · [Audit précédent](../20261224-163141-b059660/index.md)

Avis indépendant v6 publié par le coordinateur. Branche story/057-validation, base et HEAD b0596607ed54a3e17b8f762b6625023b6052dda7, référence historique 9664d2d. Tâches 001 à 012, Python, CI, guides et skills. Avant publication, 17 modifications, quatre suppressions et 105 fichiers non suivis, index Git vide. Six écarts IDE locaux et demande de nettoyage distincte. Aucun changement de parcours UI, contrat HTTP ou migration. Navigation et navigateur non applicables.

## Critères et risques

| Critère | Contrôle et preuve | Résultat |
| --- | --- | --- |
| C1 coût | tools/test_validation_metrics.py, [mesures](../../../../guides/workflow.md), build/057/c6/measures.json | 27 comparaisons historiques concordantes. Trois paires froid/chaud en ms 2608/2458, 2617/2436, 2394/2410. Trois appels évités sur trois, aucune divergence. Latence exploratoire, tokens et coûts inconnus |
| C2 invalidation | tools/test_validation_evidence.py et tools/test_validation_summary.py | Dépendance et profil modifiés à SHA fixe, rapport incomplet ou corrompu et interruption couverts. Seules les preuves complètes compatibles sont réutilisées |
| C3 promotion | [Reçu 003](../../cycles/006/task-003.md), summary.json, full.json, jenkins/summary.txt | Synthèses pass sans attente, promotion false. Build isolé unique SUCCESS. Refus de la preuve locale seule et priorité au contrôle complet vérifiés |
| C4 reprise | tools/test_validation_summary.py et guide technique | Deux attentes sans relance, une reprise après réception, aucun succès restauré depuis une attente altérée. JSON expurgé et rapports. Concurrence réelle et nombre de missions externes non mesurés |

## Exécution et diagnostics

Preuves privées sous build/057/c6. Contrôles exécutés par le coordinateur et relus par v6.

- Windows, python -B -m unittest ci.test_python_checks ci.test_broker, 42 tests en 6,527 s. Découverte outils 45 en 86,445 s et cycle 16 en 0,903 s. Codes 0. Voir tests.log, tools.log et loop.log.
- python -B tools/workflow.py --story 057 local et séparément sur archive en conteneur, [registre](../../cycles/006/missions.json) avec --missions et git diff --check codes 0. Avertissements de conversion LF/CRLF sur profil IDE et ci/README.md.
- [Reçu 012](../../cycles/006/task-012.md), PyCharm 2026.3.2, JDK 25.0.5.1, Project Default Git, systèmes séparés, 22 fichiers de référence et 30 candidats. Politique regressions-v1. comparison.json code 0, new 0, worsened 0, unchanged 16 dont deux avertissements et quatorze faibles, improved 0, resolved 0. Les deux nouveaux diagnostics du cycle 005 ont disparu. Empreintes start.json et end.json identiques. Synthèses normale et --full codes 0, actions continue et review.
- Jenkins jetable review 1, six étapes code 0. Quick 73489 ms, Python 3.13.7 Git 2.47.3, 45 outils et 16 cycle sans omission. Java 25, 140 tests en 30465 ms. Web 76 tests en 3928 ms. Contrat 14263 ms, build 8305 ms et paquet 4312 ms. Aucun échec, comptage indépendant des avertissements applicatifs indisponible.

## Conception et traçabilité

ci/python_checks.py sépare collecte et validation des compteurs. SUITES et complete centralisent le contrat du manifeste v2 avec relecture des archives v1 dans ci/evidence.py. La persistance des preuves reste séparée du verdict et la reprise utilise une transaction SQLite. Sandbox.python est initialisé. Code et tests en anglais.

B01 résolu sur 63c76c3973c90c2cf7f0d686b2d693f2930b3ff5, arbre dd67c280ccb34c17a02b46b5ffe68fdbd50b5961, tentative 83b7358bdc32420c870e5bd77d45bb1b. Le rapprochement des 117 chemins après normalisation LF repose sur matches.json du coordinateur. Manifeste v2, six rapports et paquet vérifiés par r3. Aucun cache de résultats local. Reçus et renommages ultérieurs hors SHA testé. Toute livraison exige un nouveau build sur le SHA publié.

## Gouvernance et réserves

[Décision 011](../../cycles/006/task-011.md) et [suivi](../../cycles/006/suivi.md) confirment la reprise autorisée après B09. Docker et Jenkins réservés au parent. Les 75 résultats antérieurs restent exclus. Aucune validation rétroactive. a11 et r11 ont examiné la décision, a12 et r12 la correction B08, r3 la preuve B01. Aucun dépassement observé au cycle 006. Un registre déclaratif ne démontre pas l’isolation effective.

v6 indépendant des auteurs, passes séquentielles V1 périmètre et métier, V2 régression, architecture, robustesse, sécurité et performance, V3 couverture, V4 lecture des preuves statiques, d’exécution et non fonctionnelles, V5 exclue en audit, V6 traçabilité, gouvernance et synthèse. Indépendance entre passes limitée. Durées individuelles et coûts indisponibles. Faire relire les preuves de livraison par un tiers, surveiller la contention et les temps de quick. Renforcement facultatif du test de mutation du compteur attendu signalé par r12.

B09, B08 et B01 clos. B02 à B07 couverts sans réouverture identifiée. Aucune fiche ouverte ni tâche supplémentaire.

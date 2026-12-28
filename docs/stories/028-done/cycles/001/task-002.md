
# Tâche 002 — maintien ouvert

Base 7fba426, 27 décembre 2026 à partir de 13 h 02. Missions a2 r2 b2 s2. Modèles et coût non relevés. Runtime et dashboard dans ci, bandeau dans src/main et test dans src/test. Voir ci/README.md. Reprise unique sur Location, Host, Origin, journaux et inventaire. Preuves négatives build/retry-probe-red2-*.log. Commandes après correction, codes 0.

- Gradle JDK 25 Checkstyle TestDeploymentTest quarkusBuild dans build/runtime-gradle-2.log, 28 avertissements Vert.x.
- python -B -m unittest ci.test_deployment_runtime, 7 tests. node --test ci/proxy.test.cjs, 3 tests. python -B -m unittest ci.test_deployment ci.test_broker, 92 succès. Un échec de promotion antérieur non reproduit seul ni dans deux relances. python -B tools/workflow.py --story 028 réussi.
- python -B -m ci.probe_deployment, build/retry-probe-docker.log. Deux instances distinctes sur paquet 9536d4628253fe23ebbd8600a9370d5a46a0ee814fcd48307843cfe20d7a31ef avec marqueurs séparés, refus et reprises, clavier et axe à 320 px et inventaire vide après nettoyage. Contrôleur jetable indépendant. Reçus et SHA synthétiques.

NFR A/E, R, Q et C vérifiés dans cette limite. Après reprise, avis défavorable S2, vérifier la non-transmission des paramètres de proxy personnels Docker aux conteneurs et la confidentialité de stderr du watcher. Aucune fuite réelle constatée. Tâche non renommée.

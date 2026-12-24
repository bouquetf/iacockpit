# 017 — publication sous Windows

24 décembre, bf0c614 avec modifications locales. a617 story_realisation 11 h 08 à 11 h 11. Comparaison avec build/a617, changements dans ci/evidence.py, ci/broker.py et ci/test_broker.py uniquement. Modèles non exposés, aucune substitution. Python 3.13.7, Gradle 9.9.4 sur Java 25.0.5.1, gradlew.bat --version code 0 avec avertissement accès natif. Image d8a2fb2886d4.

Avant, build/c505-lock.log et a617-459jutfl, PermissionError 5 puis collision. Après, a617-m0v79igv publication possible dès fermeture sans résidu propre. Les dossiers temporaires élevés ne sont pas lisibles par tous les relecteurs. Le lien avec la panne Jenkins historique reste plausible. Reprises Windows bornées à 500 ms et première erreur expurgée conservée.

python -B -m unittest -v ci.test_broker.EvidenceTests puis ci.test_broker.AdmissionTests.test_interrupted_package_publication, 13 verts avant et 18 après. Trois autres contrôles AdmissionTests verts dont double panne. i617 qa_increment 11 h 11 à 11 h 12, python -B -m unittest ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests 35 verts en 3,425 s, lecteur réel et refus à 0,501 s. PyCharm Project Default, ESLint et TypeScript, build/pair606, comparaisons 0 sur 35 fichiers CI et 75 web, base 8661456 sans CI, master b10e1de. Profils web normalisés LF. Aucun diagnostic.

## Suite commune 015 à 017

11 h 12 à 11 h 48. python -B -u -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build par build/c606.py, code 0, 87/87 en 2136,723 s, sans ignoré. build/c606-suite.log, c606-input.json, c606-samples.jsonl. Entrées inchangées. SHA observé avant 30 s, arrêt réel puis redémarrage, ABORTED et quick BLOCKED, aucune étape suivante. Perte au paquet, nettoyage récupéré et reprise liée réussie. Deux copies nominales, six étapes vertes et huit XML Checkstyle avant démontage, 37/18 fichiers racine, 2/1 foundation, zéro erreur ou avertissement. 402 échantillons sur 28 identifiants, 4 CPU configurés, maximum observé 3372056576 octets et 860188 Kio temporaires. Pas de garantie sur les pics instantanés.

r617 qa_robustesse 11 h 48 à 11 h 50, revue indépendante en lecture seule favorable pour chacune des trois tâches. Séparation publication, réconciliation et attente cohérente. python -B -u -m build.c606-ci3 code 0, build/c606-ci3.json trois succès en 230,337 s, détection 0,008 / 0,065 / 0,118 s. 116 observations, maximum deux et une par branche. Aucun conteneur ni réseau résiduel par label. Documentation après GO sur lecture concurrente et refus durable.

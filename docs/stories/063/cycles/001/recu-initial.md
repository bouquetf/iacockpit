# Reçu initial de la tâche 001, story 063

Sur 0178e43, auteur dev063 (story_realisation), revue review063 (story_relecture). Inventaire privé build/inputs-2.json. Le premier état n’autorise pas la clôture. Les résultats sont ceux déclarés par l’auteur sauf vérification citée.

Avant, aucun rapport détaillé archivé. Collecte et publication séparées des preuves de promotion.

- python -B -m unittest discover -s ci -t . -p 'test*report*.py' — code 0, 9 tests.
- python -B -m unittest ci.test_broker.EvidenceTests ci.test_broker.AdmissionTests.test_quick_diagnostic_recovery ci.test_runner.BrowserTests ci.test_build.ModuleReportTests ci.test_build.BatchTests ci.test_ci.MonitorTest.test_target_ref_pattern — code 0, 32 tests.
- java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy avec lib de Gradle 9.9.4 et node --check ci/runner/collect.cjs — codes 0. Un essai JaCoCo sur classe synthétique. Tests Python relancés hors bac après refus d’accès au temporaire.

python -B tools/workflow.py --story 063 et git diff --check ont rendu 0. Correspondance NFR manuelle pour cette story ancienne. Pour les deux applications web, le cache npm et le générateur 7.28.0 vérifié sont préinstallés, installWeb exclu pour préserver ces entrées.

## Relecture

review063 a reproduit un doublon masquant un échec. La synthèse perdait les mesures de phase source et risquait de manquer le rapport lors d’une interruption. Demande de reprise ciblée à fix063. Jenkins réel, droits et rétention restent à éprouver.

Les contrôles du [protocole](non-fonctionnel.md) non attestés restent à prouver. Une nouvelle empreinte implique de rejouer les contrôles touchés.

## Périmètre initial

- `ci/broker.py`
- `ci/jenkins/Dockerfile`
- `ci/jenkins/Jenkinsfile`
- `ci/jenkins/report_test.groovy`
- `ci/jenkins/reports.groovy`
- `ci/report.py`
- `ci/runner/Coverage.java`
- `ci/runner/Dockerfile`
- `ci/runner/collect.cjs`
- `ci/runner/prepare.py`
- `ci/runner/step.sh`
- `ci/runner/verify.gradle`
- `ci/test_build.py`
- `ci/test_cluster.py`
- `ci/test_report.py`

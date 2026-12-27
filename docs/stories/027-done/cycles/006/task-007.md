# 007 — accusé local tardif

Base 97325e7bd8df14c89da8e64073d6458e58071605. Python 3.13.7, JDK 25, Gradle 9.9.4. Caractérisation avant intervention a7, puis i7 favorable sur l’incrément. Coordinateur seul sur Jenkins et PostgreSQL jetables.

## R03 confirmé sur la fixture

QualificationBatchTests.healthy(), seul changement review.admitted de 100,2 à 101,2 s, détection 100,1 s. Agent de 101000 à 109000 ms. Observation de peak via wraps, sans remplacer le calcul. Avant correction, rejet endMs unavailable et seulement les deux intervalles main 101000–109000 et 110000–118000 ms. Le POST peut avoir démarré le travail avant la réponse ou avant le rapprochement après état inconnu. Registry.record horodate la première observation locale après submit ou reconcile. Le nœud Jenkins n’attend pas cet enregistrement.

Dans ci/qualification_metrics.py, queue_wait signale une attente indisponible avec motif si le démarrage observé précède l’accusé. Les marqueurs valides restent contrôlés par peak. Aucun changement de seuil, identité, admission ou verdict Jenkins. Transmettre à story-docs la différence entre les deux attentes et les bornes réelles. Dans ci/test_broker.py le cas décalé garde les trois succès et le pic de deux. Les refus sur chevauchement, marqueurs et identité restent exigés. La chronologie tardive est simulée et ne s’est pas présentée sur les six exécutions ci-dessous.

## Contrôles en série

- `python -B -m unittest ci.test_broker.QualificationBatchTests`, code 0, 8 tests en 1,921 s, inclus dans la suite suivante.
- `python -B -m unittest ci.test_broker ci.test_build`, code 0, 94 tests en 2543,174 s.
- `python -B -m ci.qualify_probe a13e18444f906ade1f9fdebdc39076ca40c94554 --concurrency`, deux piles froides consécutives, codes 0 et 0, copie Git synthétique vérifiée sur les 28 fichiers. Ressources par runner 4 CPU, 8 Gio et 10 Gio temporaires. Détection 61–158 ms, admission 95–184 ms, collecte 56–102 ms, phases 232911–355500 ms et Jenkins 268955–411665 ms. Au plus une exécution par branche et deux en tout, reprise observateur. Maximum échantillonné 2874085376 octets et 863340 Kio temporaires. Pas maximal 3,28 s, pics intermédiaires inconnus. Isolation observée dans la limite des paires échantillonnées. Inventaire final des conteneurs, volumes et réseaux des piles vide.

## Lot 1

```text
Simultaneous isolation verified runner 1ee3f89626af48a09f10798ad76e268c 17180d44bb94455bacc738785e2b4217
Simultaneous isolation verified app 17180d44bb94455bacc738785e2b4217 1ee3f89626af48a09f10798ad76e268c
Simultaneous isolation verified browser 17180d44bb94455bacc738785e2b4217 1ee3f89626af48a09f10798ad76e268c
Sampled simultaneous pairs crossAccess 0
Qualification attempt 17180d44bb94455bacc738785e2b4217 main requestedSha b0016ca863ab49019ac207fffeb81bba3cb060b8 Jenkins SUCCESS
detectionMs 91 admissionMs 184 detectionToAdmissionMs 93
cumulativeMs 232911
phase source testedSha b0016ca863ab49019ac207fffeb81bba3cb060b8 status PASS manifestSha256 404187f339c53efa5aa764fe661869af29fdcbffe32fb7cfd183120ffa8d4f5d
packageReportSha256 ff46403754804873e6e958aeaccb535ffb8440cb41392141925ec9438b8a4723
UI 52cc462653cb6994bc91aedeee3c23408b79c2282c7207201d5b48f93f5b1771 81387 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 72
build 1
jenkinsMs 268955
jenkinsTimestampMs 1798234037828 queueMs 15
agent agent1 startMs 1798234038595 queueToAgentMs 782
endMs 1798234306700
main 7 JSON files and Jenkins console checked
Attempt PASS 17180d44bb94455bacc738785e2b4217
Qualification attempt 1ee3f89626af48a09f10798ad76e268c review requestedSha 5a8da0937f6f593db9c0746be31bd48b9a0886db Jenkins SUCCESS
detectionMs 158 admissionMs 179 detectionToAdmissionMs 21
cumulativeMs 234652
phase source testedSha 5a8da0937f6f593db9c0746be31bd48b9a0886db status PASS manifestSha256 1b3bfd084f1d9455d857c2e95f2fda3c1740210b00a1f215323eac21350d5648
packageReportSha256 15619845f30151149e5073c371e9f9dcf0907fce8de6a900144ef0ddbb9f9b8c
UI 14854ade1938609ca6fa1e584d7fcd86f363480e7b1c9af7763c956f854a38f3 80883 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 56
build 1
jenkinsMs 271643
jenkinsTimestampMs 1798234037848 queueMs 0
agent agent2 startMs 1798234038595 queueToAgentMs 747
endMs 1798234309397
review 7 JSON files and Jenkins console checked
Attempt PASS 1ee3f89626af48a09f10798ad76e268c
Qualification attempt ae8f00198cb34239a54a14af1102d443 main requestedSha 702295d1c2a33e4c8f0bdedf635df37567ebb285 Jenkins SUCCESS
detectionMs 61 admissionMs 95 detectionToAdmissionMs 34
cumulativeMs 353500
phase source testedSha 702295d1c2a33e4c8f0bdedf635df37567ebb285 status PASS manifestSha256 8e7c1e0bdd7f3387c3ac74cfdc0dbe3b095d5663a4a12f23c44855061a201272
packageReportSha256 6bf95e9edfd9ed738173310e1250deb4d13951e5fe857ce7588ccafa92edfa40
phase combined testedSha b9ee7bd9344de9a174fb0452a6de15d5998e0466 status PASS manifestSha256 3f9bc90255c2af16edc623a97746d3d5996824b6bdf59801d60aeb31663320d6
packageReportSha256 c3fbfafd64d9976fb0b500223bd9571d077524ab04e2eaf94e889b83a04cca66
UI 63da5294dd9b73e21c3d32dedb2649ece71813a4dd76e4c6bf8b0293438e3728 78684 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 89
build 2
jenkinsMs 411665
jenkinsTimestampMs 1798234306819 queueMs 268813
agent agent1 startMs 1798234307010 queueToAgentMs 269004
endMs 1798234718413
main 14 JSON files and Jenkins console checked
Attempt PASS ae8f00198cb34239a54a14af1102d443
Jenkins intervals [{'job': 'main', 'agent': 'agent1', 'start_ms': 1798234038595, 'end_ms': 1798234306700, 'duration_ms': 268955}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798234038595, 'end_ms': 1798234309397, 'duration_ms': 271643}, {'job': 'main', 'agent': 'agent1', 'start_ms': 1798234307010, 'end_ms': 1798234718413, 'duration_ms': 411665}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
CAPTURED 3
```

## Lot 2

```text
Simultaneous isolation verified runner f013fad9d039432490a316bbb2e6943b 3a96898a3eb4463a9a6bfbe88a315a5c
Simultaneous isolation verified app 3a96898a3eb4463a9a6bfbe88a315a5c f013fad9d039432490a316bbb2e6943b
Simultaneous isolation verified browser 3a96898a3eb4463a9a6bfbe88a315a5c f013fad9d039432490a316bbb2e6943b
Sampled simultaneous pairs crossAccess 0
Qualification attempt f013fad9d039432490a316bbb2e6943b main requestedSha c06678358a11395140f2406d6efd567d2ffce6e8 Jenkins SUCCESS
detectionMs 72 admissionMs 129 detectionToAdmissionMs 57
cumulativeMs 237618
phase source testedSha c06678358a11395140f2406d6efd567d2ffce6e8 status PASS manifestSha256 e2a2b2cfca2dfaf1f99c3d8c09a9001da1cffd3fed1343ed4550d461587c00ba
packageReportSha256 fa1c6e6cf9a1aa871dbbf331b8eef3f4510de608cf199711c829afa21a2fa3f7
UI 552c26d16ecfcce25be50d7b6704d6f4d53bc9f895b7897317c091098da8bab4 80329 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 69
build 1
jenkinsMs 278684
jenkinsTimestampMs 1798234738134 queueMs 8
agent agent2 startMs 1798234738868 queueToAgentMs 742
endMs 1798235016703
main 7 JSON files and Jenkins console checked
Attempt PASS f013fad9d039432490a316bbb2e6943b
Qualification attempt 3a96898a3eb4463a9a6bfbe88a315a5c review requestedSha 4182dac39a0a4e80428c869edb144b8774feafcd Jenkins SUCCESS
detectionMs 112 admissionMs 127 detectionToAdmissionMs 15
cumulativeMs 237349
phase source testedSha 4182dac39a0a4e80428c869edb144b8774feafcd status PASS manifestSha256 0e7ea81b89afdfde50815b5c0d1e308d8ab19c42e0eac3fd688aa691d95fe880
packageReportSha256 b4512e24788662c381bd7ba25065fa8f5ee702f806b50253e1458e3c50574b22
UI 03c4b25b75dea53541f34945b30a2319b514454a50f203b83ec8b92aedc327c8 79228 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 60
build 1
jenkinsMs 279839
jenkinsTimestampMs 1798234738151 queueMs 0
agent agent1 startMs 1798234738869 queueToAgentMs 718
endMs 1798235017875
review 7 JSON files and Jenkins console checked
Attempt PASS 3a96898a3eb4463a9a6bfbe88a315a5c
Qualification attempt 69a8bfa5b11e45a1b0a4795cb496ab77 main requestedSha 21441dd12cde12bf747b268cc994c67521197a44 Jenkins SUCCESS
detectionMs 90 admissionMs 105 detectionToAdmissionMs 15
cumulativeMs 355500
phase source testedSha 21441dd12cde12bf747b268cc994c67521197a44 status PASS manifestSha256 037c9898334a8a8a1eb25382fe0b86a09e612fa4c051efcbbc8a549b9e5c5050
packageReportSha256 afa8e775325cd8fd3c1547bec3e222408a6b25741f9d8b431e61f31b1c07c67a
phase combined testedSha 61f99f02b0a76e77f52efaebf038a0be2f1d420e status PASS manifestSha256 a6fb9c6cacd48040938eca5dfb0c0d40618b67d4a65eb091bb68753dc9a3e3a8
packageReportSha256 98f1c1147f5b0f262f0dd5e364daa551288c237e3d4f6338afafe45a44ba47fa
UI 05bc3fe93eaeee3544eee6476d53fa159b503cbc2ace1f359dda76d9bbb0d84c 79424 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 102
build 2
jenkinsMs 407542
jenkinsTimestampMs 1798235016917 queueMs 278550
agent agent2 startMs 1798235017105 queueToAgentMs 278738
endMs 1798235424415
main 14 JSON files and Jenkins console checked
Attempt PASS 69a8bfa5b11e45a1b0a4795cb496ab77
Jenkins intervals [{'job': 'main', 'agent': 'agent2', 'start_ms': 1798234738868, 'end_ms': 1798235016703, 'duration_ms': 278684}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798234738869, 'end_ms': 1798235017875, 'duration_ms': 279839}, {'job': 'main', 'agent': 'agent2', 'start_ms': 1798235017105, 'end_ms': 1798235424415, 'duration_ms': 407542}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
CAPTURED 3
```

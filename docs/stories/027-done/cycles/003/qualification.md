# Qualification du 25 décembre sur le pipeline 027

Sondes du coordinateur en série après reprise a3b, avec les images de [la mesure de concurrence](mesures.md). Jenkins jetable. Les URL locales ont expiré. Les copies de travail isolées utilisent la même installation pour les deux tentatives. Aucune hypothèse de purge des caches de l’hôte. Un épuisement de ressources ou un signal perdu entre deux mesures reste à exclure indépendamment.

## Paquets combinés

`python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --copies 2` de 09h12 à 09h23, code 0. Le SHA après UI désigne le paquet. Chacun a été vérifié sur son propre build. Le refus BLOCKED sans revue est vérifié sur chacun. Compteurs de traces présents, aucune relecture manuelle attestée.

```text
Python 3.13.7 runner sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4 browser sha256:7a30fd4b12e9f2fd789cf9e5b4e18f2943cec1eeef0ac662f4348c8979e2523c
Reviewed root 97325e7bd8df14c89da8e64073d6458e58071605 target f80abb00aab7bd34c22bb785c590cb5ef096f7cc source fee7c8e261437935625e16e2b90c042743703769
Verification ms 80 versions {'checkstyle': '10.26.1', 'generator': '7.28.0', 'gradle': '9.9.4', 'image': 'sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4', 'java': '25', 'node': '22.20.0', 'npm': '10.9.3', 'postgres': 'postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a', 'quarkus': '3.40.2'} {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
http://127.0.0.1:57453/job/main/1/
combined merge tested e445f212908901edbd2234129026b64eac558bbc
Parent f80abb00aab7bd34c22bb785c590cb5ef096f7cc
Parent fee7c8e261437935625e16e2b90c042743703769
http://127.0.0.1:57453/job/main/1/
combined merge tested e445f212908901edbd2234129026b64eac558bbc
Parent f80abb00aab7bd34c22bb785c590cb5ef096f7cc
Parent fee7c8e261437935625e16e2b90c042743703769
UI 83ffbc00e640dbddcb3665f19f7335e180d5550b7c78bed4acdb50fb41697af2 44887 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
Verified Jenkins receipt e7ac06dc3c458e3633d15181e9557157215de0b3c7f8dc733f73dd5976419ca2 310260 ms
Copy c1abe31be2ff490f9c12294071db2910 {'jenkinsMs': 310260, 'collectionMs': 80, 'admissionMs': 75, 'source_quickMs': 50014, 'source_javaMs': 29184, 'source_webMs': 3901, 'source_contractMs': 14155, 'source_buildMs': 8200, 'source_packageMs': 4405, 'combined_quickMs': 50131, 'combined_javaMs': 29035, 'combined_webMs': 3905, 'combined_contractMs': 14097, 'combined_buildMs': 8258, 'combined_packageMs': 51131} residual resources 0, leaked token markers 0
Verification ms 73 versions {'checkstyle': '10.26.1', 'generator': '7.28.0', 'gradle': '9.9.4', 'image': 'sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4', 'java': '25', 'node': '22.20.0', 'npm': '10.9.3', 'postgres': 'postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a', 'quarkus': '3.40.2'} {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
http://127.0.0.1:57453/job/main/2/
combined merge tested e445f212908901edbd2234129026b64eac558bbc
Parent f80abb00aab7bd34c22bb785c590cb5ef096f7cc
Parent fee7c8e261437935625e16e2b90c042743703769
http://127.0.0.1:57453/job/main/2/
combined merge tested e445f212908901edbd2234129026b64eac558bbc
Parent f80abb00aab7bd34c22bb785c590cb5ef096f7cc
Parent fee7c8e261437935625e16e2b90c042743703769
UI 8128965a74d1a343e84e3250282e234be0092b88b44f56fc08e460c9170cab85 46475 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
Verified Jenkins receipt 4558fc71f70df2016e7cbfd30f760efee4a1f4b1446085dd5a71ed502e2bb34e 323932 ms
Copy 71417c94c5304c2e9d85c1d83e410241 {'jenkinsMs': 323932, 'collectionMs': 73, 'admissionMs': 33, 'source_quickMs': 52165, 'source_javaMs': 30557, 'source_webMs': 3994, 'source_contractMs': 14517, 'source_buildMs': 8572, 'source_packageMs': 4334, 'combined_quickMs': 51133, 'combined_javaMs': 31154, 'combined_webMs': 4069, 'combined_contractMs': 14495, 'combined_buildMs': 8640, 'combined_packageMs': 52183} residual resources 0, leaked token markers 0
Absolute differences {'jenkinsMs': 13672, 'collectionMs': 7, 'admissionMs': 42, 'source_quickMs': 2151, 'source_javaMs': 1373, 'source_webMs': 93, 'source_contractMs': 362, 'source_buildMs': 372, 'source_packageMs': 71, 'combined_quickMs': 1002, 'combined_javaMs': 2119, 'combined_webMs': 164, 'combined_contractMs': 398, 'combined_buildMs': 382, 'combined_packageMs': 1052}
```

## Frontières

Même commande avec `--boundaries` seul de 09h23 à 09h33, code 0. Les refus Jenkins et la décision FAIL vérifiée dans la sonde sont attendus. Les premières phases ont réussi. L’échec intervient sur la combinaison uniquement.

```text
Jenkins +0.0s cycle id=baf0b416cef04a66820217a51be82c40 sha=d44c4c647c3cccb6410ace8493d5b72a0a74ff7a state=running
agent2 baf0b416cef04a66820217a51be82c40 quick PASS 50822 verified
agent2 baf0b416cef04a66820217a51be82c40 java PASS 29277 verified
agent2 baf0b416cef04a66820217a51be82c40 web PASS 3928 verified
agent2 baf0b416cef04a66820217a51be82c40 contract PASS 14281 verified
agent2 baf0b416cef04a66820217a51be82c40 build PASS 8270 verified
agent2 baf0b416cef04a66820217a51be82c40 package PASS 4307 verified
agent2 baf0b416cef04a66820217a51be82c40 combined-quick FAIL 29986 module dependency cycle
Batch complete: 1 attempts in 171.5s
Jenkins FAILURE
http://127.0.0.1:64090/job/main/1/
combined merge tested b60f9b6abe48aa76f1f217aea041a3b7eafe2e9d
Parent 694a4695ebbb725961c177d1e4253a6cd533e7a6
Parent d44c4c647c3cccb6410ace8493d5b72a0a74ff7a
Jenkins +0.0s dependency id=7728eb00aab44758ac8189c9cab59f62 sha=5466044e77fe0f55753f595fb113887ec74f4733 state=running
agent2 7728eb00aab44758ac8189c9cab59f62 quick PASS 50501 verified
agent2 7728eb00aab44758ac8189c9cab59f62 java PASS 29620 verified
agent2 7728eb00aab44758ac8189c9cab59f62 web PASS 3959 verified
agent2 7728eb00aab44758ac8189c9cab59f62 contract PASS 14263 verified
agent2 7728eb00aab44758ac8189c9cab59f62 build PASS 8557 verified
agent2 7728eb00aab44758ac8189c9cab59f62 package PASS 4288 verified
agent2 7728eb00aab44758ac8189c9cab59f62 combined-quick FAIL 48403 forbidden module dependency
Batch complete: 1 attempts in 189.3s
Jenkins FAILURE
http://127.0.0.1:64090/job/main/2/
combined merge tested 10108c0ed870bcf0690d59e622e4caf6d6ff5ebf
Parent 77f5d476b3fcfe452a8f7921106824be1a25fc53
Parent 5466044e77fe0f55753f595fb113887ec74f4733
Jenkins +0.0s gateway id=0b45b9dffc56403e9921dfe14fb41275 sha=7903dbcb40755b1cf03df6265949a5f82709f2b8 state=running
agent2 0b45b9dffc56403e9921dfe14fb41275 quick PASS 50493 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 java PASS 29657 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 web PASS 3942 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 contract PASS 14146 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 build PASS 8409 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 package PASS 4430 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 combined-quick PASS 50618 verified
agent2 0b45b9dffc56403e9921dfe14fb41275 combined-java FAIL 29513 gateway boundary violation
Batch complete: 1 attempts in 220.0s
Jenkins FAILURE
http://127.0.0.1:64090/job/main/3/
combined merge tested f6557778cd1fe11c99c3ad8ebe0736a5e12e6954
Parent f70b73528719b17ba24dea21aa590af88860d501
Parent 7903dbcb40755b1cf03df6265949a5f82709f2b8
```

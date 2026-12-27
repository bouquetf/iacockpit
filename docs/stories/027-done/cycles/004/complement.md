# Complément automatique après relecture

## Deux builds verts, 15h29–15h32

Autre tentative en avance rapide dans une nouvelle pile. Vérifier les entrées de promotion du build réussi. Sur une copie jetable de ses preuves, remplacer séparément package.tar puis le bloc navigateur du rapport package.json par ceux de la combinaison 486125724a5e4e1685742b56afa1c631 de [la série isolée](focus.md). Vérifier que les empreintes des paquets diffèrent. verified_passes refuse les deux substitutions, puis retrouve les manifestes originaux après restauration. Les empreintes des manifestes n’ont pas été recalculées pour masquer les substitutions. Ce contrôle ne teste pas une revue approuvée.

```text
UI c968f5770c7566e6e38b372e2d5673d60fadaea3243de823273a17c98a546f3d 44973 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
GREEN 97050d12ce1d46c9a5646f0678b9c311 6d447b4df36dff8ba17bb23752f3d423644e26c1 review 1 c968f5770c7566e6e38b372e2d5673d60fadaea3243de823273a17c98a546f3d ac475cf7fc4e6ff6bf1de2fd834878e30d7a1ae39ee932da524d45fd3d542fd0
REFUSED other green package
REFUSED other green browser report
RESTORED
```

## Troisième lot concurrent, 15h32–15h39

Même sonde de concurrence, avec collecte complémentaire en fin de lot des intervalles et des rapports. Code 0. La durée Jenkins, la somme des étapes et les marqueurs de journal sont distincts. Trois durées sous 1 800 000 ms et contrôles de concurrence réussis. Chaque ligne DURATION donne tentative, horodatage Jenkins, durée Jenkins et cumul des étapes en ms puis marqueurs. Un lot vert après deux rouges confirme l’intermittence. Ne pas en déduire une correction ni l’absence de saturation entre relevés.

```text
76e7bafb7bb94165920aeb3097097e53 4488c9a966cf38b780e7d4a77e93c46514382844 01ebd1ec5a17d6eead54814449425cc7c7a43838f175a08d532d001e2ef8324f build 1 detectionMs 63 collectionMs 88 cumulativeMs 287503 browserMs 48452 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
ffde6931682e4497b18938a1bb4a7437 cf3daaffa90b3d027ee146cc174984afed029621 39044589960df546753dae93bb1cd467977694987dfcc43d4d4653ecb5f3b6f1 build 1 detectionMs 100 collectionMs 56 cumulativeMs 170288 browserMs 49424 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
da777a01eb2341009d0480c57830d9ce 33d3ec6726ee5b59f1cf2a573e3867fb0503c763 230c7f9be4ea25fd0fcfb5f5b20c41d699a2ad9194fd167f22ec2dd5086f9c61 build 2 detectionMs 61 collectionMs 65 cumulativeMs 165984 browserMs 45550 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
Jenkins intervals [{'job': 'main', 'agent': 'agent2', 'start_ms': 1798209169879, 'end_ms': 1798209493312, 'duration_ms': 324111}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798209169879, 'end_ms': 1798209368910, 'duration_ms': 199712}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798209369120, 'end_ms': 1798209557156, 'duration_ms': 188210}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
UI 01ebd1ec5a17d6eead54814449425cc7c7a43838f175a08d532d001e2ef8324f 48452 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
REPORT 76e7bafb7bb94165920aeb3097097e53 SUCCESS
DURATION 76e7bafb7bb94165920aeb3097097e53 1798209169253 324111 287503 [('agent2', '1798209169879')] ['1798209493312']
UI 39044589960df546753dae93bb1cd467977694987dfcc43d4d4653ecb5f3b6f1 49424 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
REPORT ffde6931682e4497b18938a1bb4a7437 SUCCESS
DURATION ffde6931682e4497b18938a1bb4a7437 1798209169266 199712 170288 [('agent1', '1798209169879')] ['1798209368910']
UI 230c7f9be4ea25fd0fcfb5f5b20c41d699a2ad9194fd167f22ec2dd5086f9c61 45550 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
REPORT da777a01eb2341009d0480c57830d9ce SUCCESS
DURATION da777a01eb2341009d0480c57830d9ce 1798209368999 188210 165984 [('agent1', '1798209369120')] ['1798209557156']
PEAK 3 2
OBS ffde6931682e4497b18938a1bb4a7437 runner-or-db 52f7b5f807 15 400000 100000 2577498112 8589934592 nr_periods=1060 nr_throttled=143 throttled_usec=24828318 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 76e7bafb7bb94165920aeb3097097e53 runner-or-db 9e79fa474e 14 400000 100000 2624303104 8589934592 nr_periods=1011 nr_throttled=145 throttled_usec=26222705 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 76e7bafb7bb94165920aeb3097097e53 runner-or-db e95ff227e3 15 400000 100000 2620649472 8589934592 nr_periods=1050 nr_throttled=140 throttled_usec=22805164 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS da777a01eb2341009d0480c57830d9ce runner-or-db 468334a091 14 400000 100000 2444668928 8589934592 nr_periods=1026 nr_throttled=137 throttled_usec=24177452 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
```

Aucune mise à jour des contrôles du produit. Le travail de validation manuelle reste différé.

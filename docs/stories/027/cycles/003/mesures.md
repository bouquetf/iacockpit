# N4 — trois demandes, deux branches avec navigateur

Le 25 décembre, 08h50–08h57, coordinateur seul, `python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --concurrency`, code 0. Une combinaison sur main et deux avances rapides sur review. L’observateur redémarre avant la seconde mise à jour de review. Durées Jenkins par ordre de démarrage de 338 157, 215 060 et 186 914 ms, chacune inférieure à 1 800 000 ms. Détection depuis la mise à jour Git en 62, 87 et 48 ms. Aucun chevauchement sur une même branche. Contrôle croisé des deux runners, recherche des marqueurs dans les sorties et contrôle des ressources du propriétaire après exécution réussis. Fermeture de la pile observée.

Extraits triés dans l’ordre du journal. Les trois derniers identifiants longs de chaque ligne de détection sont la tentative, le SHA testé et le SHA-256 du paquet. Les relevés sont discontinus et limités aux conteneurs indiqués. Pas de conclusion exhaustive sur l’hôte, les bases ou les intervalles non échantillonnés. Cette exécution précède le dernier filtrage des exceptions du courtier. Elle n’approuve aucune promotion.

```text
Python 3.13.7 runner sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4 browser sha256:7a30fd4b12e9f2fd789cf9e5b4e18f2943cec1eeef0ac662f4348c8979e2523c
Reviewed root 97325e7bd8df14c89da8e64073d6458e58071605 target 96db577b0441cde30fdb970fff2fbf6edd69e318 source 7e48390151acc5d7039da073e7c7745490a6025c
a5e7507393eb4e5fbd67246b771f3906 admission delay (ms) 104
cf8944b0c0e3463ca995310a0cae5a9e admission delay (ms) 99
a5e7507393eb4e5fbd67246b771f3906 admission delay (ms) 104
cf8944b0c0e3463ca995310a0cae5a9e admission delay (ms) 99
c552076cec5d457bb0d6f909e0196fca admission delay (ms) 59
agent2 a5e7507393eb4e5fbd67246b771f3906 quick PASS 57055 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e quick PASS 57104 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 java PASS 35245 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e java PASS 35355 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e web PASS 4421 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 web PASS 4469 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e contract PASS 17458 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 contract PASS 16640 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 build PASS 9249 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e build PASS 9283 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 package PASS 3847 verified
agent1 cf8944b0c0e3463ca995310a0cae5a9e package PASS 55400 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-quick PASS 54962 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-java PASS 31819 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-web PASS 3991 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-contract PASS 15732 verified
agent1 c552076cec5d457bb0d6f909e0196fca quick PASS 53583 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-build PASS 9255 verified
agent1 c552076cec5d457bb0d6f909e0196fca java PASS 33266 verified
agent1 c552076cec5d457bb0d6f909e0196fca web PASS 4138 verified
agent1 c552076cec5d457bb0d6f909e0196fca contract PASS 15769 verified
agent2 a5e7507393eb4e5fbd67246b771f3906 combined-package PASS 53838 verified
agent1 c552076cec5d457bb0d6f909e0196fca build PASS 8863 verified
agent1 c552076cec5d457bb0d6f909e0196fca package PASS 50058 verified
a5e7507393eb4e5fbd67246b771f3906 runner 2650057498a7 56 samples at 2s plus polling overhead, max gap seconds 3.04 peak interval CPU cores 3.9 sampled memory bytes 2514817024 sampled /tmp KiB 862924
cf8944b0c0e3463ca995310a0cae5a9e runner 4ebe39055c27 58 samples at 2s plus polling overhead, max gap seconds 3.06 peak interval CPU cores 4.02 sampled memory bytes 2564517888 sampled /tmp KiB 862872
cf8944b0c0e3463ca995310a0cae5a9e app ed256f469db2 20 samples at 2s plus polling overhead, max gap seconds 2.53 peak interval CPU cores 1.51 sampled memory bytes 356433920 sampled /tmp KiB 92656
cf8944b0c0e3463ca995310a0cae5a9e browser 59cc8be2a8fd 17 samples at 2s plus polling overhead, max gap seconds 2.5 peak interval CPU cores 1.86 sampled memory bytes 674045952 sampled /tmp KiB 145928
a5e7507393eb4e5fbd67246b771f3906 runner 057c592da222 51 samples at 2s plus polling overhead, max gap seconds 2.5 peak interval CPU cores 3.8 sampled memory bytes 2524942336 sampled /tmp KiB 862916
c552076cec5d457bb0d6f909e0196fca runner fa831be9824d 52 samples at 2s plus polling overhead, max gap seconds 2.46 peak interval CPU cores 3.74 sampled memory bytes 2635481088 sampled /tmp KiB 862912
a5e7507393eb4e5fbd67246b771f3906 app de99d4d5ed61 20 samples at 2s plus polling overhead, max gap seconds 2.47 peak interval CPU cores 1.44 sampled memory bytes 339619840 sampled /tmp KiB 92656
a5e7507393eb4e5fbd67246b771f3906 browser 80ea7b81b768 17 samples at 2s plus polling overhead, max gap seconds 2.47 peak interval CPU cores 1.82 sampled memory bytes 673288192 sampled /tmp KiB 143004
c552076cec5d457bb0d6f909e0196fca app 3fbc3a82e0c5 20 samples at 2s plus polling overhead, max gap seconds 2.29 peak interval CPU cores 0.9 sampled memory bytes 360185856 sampled /tmp KiB 92656
c552076cec5d457bb0d6f909e0196fca browser 1d0871c37357 17 samples at 2s plus polling overhead, max gap seconds 2.3 peak interval CPU cores 1.76 sampled memory bytes 733380608 sampled /tmp KiB 142228
a5e7507393eb4e5fbd67246b771f3906 ebac679fd66e9935230819cfcfc7100e1f118958 8160bec1b74c874b3c7e80731d186529c9934f2dd6c050576033d1aac4479573 build 1 detectionMs 62 collectionMs 85 cumulativeMs 296102 browserMs 48156 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
cf8944b0c0e3463ca995310a0cae5a9e 071429278745d0ae00c77b18e604d200fece77a4 1698747756c448c6e9171847bbcba00bc42cd586210a9b577cc36fa22ca919d6 build 1 detectionMs 87 collectionMs 35 cumulativeMs 179021 browserMs 49764 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
c552076cec5d457bb0d6f909e0196fca 02b8052e3e86c9b1b335f32607dc75454cf18029 1128651f70c0daa18c44215a0727c180743cd37de94e3485d3474720b81feb6d build 2 detectionMs 48 collectionMs 36 cumulativeMs 165677 browserMs 45194 {'playwright': '1.66.1', 'axe': '4.14.1', 'adapter': '4.14.1'}
Jenkins intervals [{'job': 'main', 'agent': 'agent2', 'start_ms': 1798185055366, 'end_ms': 1798185392874, 'duration_ms': 338157}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798185055366, 'end_ms': 1798185269790, 'duration_ms': 215060}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798185270005, 'end_ms': 1798185456748, 'duration_ms': 186914}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
```

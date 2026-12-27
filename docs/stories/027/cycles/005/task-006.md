# 006 — collecte par tentative

25 décembre, 19h15 à 21h07. Base 97325e7bd8df14c89da8e64073d6458e58071605. Python 3.13.7, JDK 25, Gradle 9.9.4, Playwright 1.66.1, axe et adaptateur 4.14.1. Même parc et images que [005](task-005.md). Coordinateur seul sur Jenkins, PostgreSQL, Docker et navigateur jetables. Chiffres locaux, aucune conclusion sur les archives de production.

## Reproduction et contrôle

Sur la copie 04899cdbe76bc9979e92899de53a6d00fba1737f, trois résultats, interruption au premier défaut navigateur avant restitution des trois bilans, code 1. Première correction a6 sur bd7ebdd9a6197081bcb667ec3aea09b2507e76f9, trois bilans malgré le refus. i6 a relevé le manque de preuve simultanée et le retour de probe. Reprise a6b, deux avances rapides puis demande combinée après reprise sur main avec vérification de la pointe jetable. Le test de seuil visait alors une avance rapide, 1 échec sur 10. Ciblage par SHA après reprise, 10/10 verts. Test distinct sur deux paires app et navigateur et bases internes, chaque projet témoin reste propre à sa paire après rechargement, contrôle des espaces réseau et stockage et des marqueurs réussi.

- `python -B -m unittest ci.test_build ci.test_broker` dans le worktree, code 0, 90 tests en 2543,853 s. Vérifications de pièces, interruptions, délais, saturation et rejets incluses.
- `python -B -m ci.qualify_probe ae27119b5a199db60007cee58d27a8a63dfbbeb8 --concurrency` sur copie Git temporaire uniquement. Deux piles froides consécutives, codes 0 et 0. Un agent par branche au plus, deux au total. Chacun des six paquets a passé 47 parcours et 14 contrôles axe. Deux passages supplémentaires sur piles neuves, injection sur la seule source jetable d’un message différent à 320 px en cas de refus. Tri des résultats réels de measured_batch par SHA source avant lecture, erreur en premier puis en dernier, codes 1 et 1. Aucun résultat modifié. Trois bilans par passage avant démontage, deux PASS et un REJECTED pour les injections, cas 7 et 8 et empreintes des traces disponibles. Marqueur de fin absent en échec, aucune déduction des intervalles complets pour ces lots.
- Sur les douze tentatives, détection 51–154 ms, admission 63–188 ms, collecte 68–109 ms, phases cumulées 221942–356349 ms, Jenkins 255060–413547 ms. Limites 4 CPU, 8 Gio et 10 Gio temporaires par runner. Maximum observé 2839891968 octets et 863168 Kio temporaires. Pas maximal observé 3,63 s, pics instantanés entre lectures inconnus. Séparation observée sur les trois rôles. Contrôles de sortie et nettoyage conservés, inventaire final conteneurs, volumes et réseaux ci025- et iacockpit027- vide. Aucun accès croisé constaté dans ces essais.
- Pour lire à 80 ou 120 colonnes après démontage, activer le retour à la ligne, rechercher Qualification attempt puis Attempt, rapprocher job, build, phase et empreintes. Ne pas traiter une fin absente comme un succès. Transmettre ces limites à story-docs en cas de GO.

## Sain A

```text
Simultaneous isolation verified runner f2d063ed9fed4ac39370060c20ffd4b6 2b1ecad1ffb24efa80823753858a8f2a
Simultaneous isolation verified app 2b1ecad1ffb24efa80823753858a8f2a f2d063ed9fed4ac39370060c20ffd4b6
Simultaneous isolation verified browser f2d063ed9fed4ac39370060c20ffd4b6 2b1ecad1ffb24efa80823753858a8f2a
Sampled simultaneous pairs crossAccess 0
Qualification attempt 2b1ecad1ffb24efa80823753858a8f2a main requestedSha 88ce7566ec38bfc3e6e5353c162b560089bf9178 Jenkins SUCCESS
detectionMs 79 admissionMs 171 detectionToAdmissionMs 91
cumulativeMs 229267
phase source testedSha 88ce7566ec38bfc3e6e5353c162b560089bf9178 status PASS manifestSha256 122fa02eb4ee0dbd5d25d2b6c9c566fd64ff762c4c523ac09acbd016f1924ecc
packageReportSha256 4d9717d69294065cc94d6f10308f60c9bd0e8dc7b5484bd17bc05cdb91f96009
UI 1584280dafe1ffe2c349cf5b1267b2c0e9d9114b34381d7c150b752fb137300c 80248 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 70
build 1
jenkinsMs 261039
jenkinsTimestampMs 1798226444559 queueMs 5
agent agent1 startMs 1798226445177 queueToAgentMs 623
endMs 1798226705547
main 7 JSON files and Jenkins console checked
Attempt PASS 2b1ecad1ffb24efa80823753858a8f2a
Qualification attempt f2d063ed9fed4ac39370060c20ffd4b6 review requestedSha 71f6700495fc5148e711ce15f83088dee824bb3a Jenkins SUCCESS
detectionMs 150 admissionMs 162 detectionToAdmissionMs 12
cumulativeMs 230109
phase source testedSha 71f6700495fc5148e711ce15f83088dee824bb3a status PASS manifestSha256 d983854918ed5d23799e02af8936499abca01252f52602266a5f86b90e820a00
packageReportSha256 09a7a11ee229bc6fa68877dab97f49fe2247f3afeea0947c3f1cb6319134d50e
UI 32a294ab945b442f519ec63307f7d241c831129d373745729e77c663e26e7260 80198 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 68
build 1
jenkinsMs 259814
jenkinsTimestampMs 1798226444575 queueMs 0
agent agent2 startMs 1798226445177 queueToAgentMs 602
endMs 1798226704323
review 7 JSON files and Jenkins console checked
Attempt PASS f2d063ed9fed4ac39370060c20ffd4b6
Qualification attempt 08e5813a1dbe4909b42719a6c99cb9fb main requestedSha 3aab054c7eaaf51e63d409c7cc901f4ee8b7f854 Jenkins SUCCESS
detectionMs 51 admissionMs 63 detectionToAdmissionMs 12
cumulativeMs 345596
phase source testedSha 3aab054c7eaaf51e63d409c7cc901f4ee8b7f854 status PASS manifestSha256 95f9be1c03f2c10f701c012e93c2079e30f0147d803faf8391418d444a0ab76e
packageReportSha256 e2718f54b219f970a370c1a84a6af9101b945826e7e197a2412c574c2e54b50b
phase combined testedSha 3e6d4b29083d2a5fd55af456087684d5eda0e7a8 status PASS manifestSha256 2ef23bd7f320ff2caebeb1be384a8940a80f35205d8b2e2d389f678b7954099e
packageReportSha256 6b8cc927ace48687ceedccfd2aaa25de689f6ffb4b57675e4ea053db10bc08c4
UI a57cdf80b82472c8e2ff2ddceb972203aafc8a7560e769cd2baab6a67552e5d2 74049 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 91
build 2
jenkinsMs 392391
jenkinsTimestampMs 1798226705619 queueMs 260903
agent agent2 startMs 1798226705738 queueToAgentMs 261022
endMs 1798227097951
main 14 JSON files and Jenkins console checked
Attempt PASS 08e5813a1dbe4909b42719a6c99cb9fb
Jenkins intervals [{'job': 'main', 'agent': 'agent1', 'start_ms': 1798226445177, 'end_ms': 1798226705547, 'duration_ms': 261039}, {'job': 'review', 'agent': 'agent2', 'start_ms': 1798226445177, 'end_ms': 1798226704323, 'duration_ms': 259814}, {'job': 'main', 'agent': 'agent2', 'start_ms': 1798226705738, 'end_ms': 1798227097951, 'duration_ms': 392391}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
CAPTURED 3
```

## Sain B

```text
Simultaneous isolation verified runner e89e74cf06354dae99936bbd787cae43 1aa6b2b66f6b4488b6ac350343b64c8f
Simultaneous isolation verified app 1aa6b2b66f6b4488b6ac350343b64c8f e89e74cf06354dae99936bbd787cae43
Simultaneous isolation verified browser 1aa6b2b66f6b4488b6ac350343b64c8f e89e74cf06354dae99936bbd787cae43
Sampled simultaneous pairs crossAccess 0
Qualification attempt 1aa6b2b66f6b4488b6ac350343b64c8f main requestedSha abdb2fd6a4afef1d2ce3925832e32fcdb8c8283d Jenkins SUCCESS
detectionMs 96 admissionMs 177 detectionToAdmissionMs 81
cumulativeMs 243477
phase source testedSha abdb2fd6a4afef1d2ce3925832e32fcdb8c8283d status PASS manifestSha256 e7c09017e711e90e7ca27086662a593b95edd38ffa3593d40510d4a2044b1485
packageReportSha256 9436330d464fdcfa5f67370afdb5981d37aa42f1d666dc4cd6f640d0bc22a03e
UI 195a0b8b8e36cd6562305824713bbaa57af21ea7f99b9e744a63369b44b5291c 82832 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 77
build 1
jenkinsMs 276723
jenkinsTimestampMs 1798227120943 queueMs 9
agent agent2 startMs 1798227121829 queueToAgentMs 895
endMs 1798227397574
main 7 JSON files and Jenkins console checked
Attempt PASS 1aa6b2b66f6b4488b6ac350343b64c8f
Qualification attempt e89e74cf06354dae99936bbd787cae43 review requestedSha 11710744c8ab54aa8f72b85b200f3aab0c255978 Jenkins SUCCESS
detectionMs 154 admissionMs 172 detectionToAdmissionMs 18
cumulativeMs 243171
phase source testedSha 11710744c8ab54aa8f72b85b200f3aab0c255978 status PASS manifestSha256 2c0f80b10fea4320159f0a2ab5730d632eb77ad0b494d92bad9bd1b74bbd56ff
packageReportSha256 3a3949052b364e20be6e723bc202e75bea60e6622ba954483d8eabc999507e4a
UI f5ed51af00fa2fbfe9622db50de020744be24ac51e4cb7b3df06ce1c053711a7 82052 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 70
build 1
jenkinsMs 276704
jenkinsTimestampMs 1798227120966 queueMs 0
agent agent1 startMs 1798227121829 queueToAgentMs 863
endMs 1798227397576
review 7 JSON files and Jenkins console checked
Attempt PASS e89e74cf06354dae99936bbd787cae43
Qualification attempt dc47cf2d012b41cfaa145995b8b476e8 main requestedSha b0872c87abb66dd6c3ab1c01b7574543e8b2c93b Jenkins SUCCESS
detectionMs 74 admissionMs 91 detectionToAdmissionMs 18
cumulativeMs 350163
phase source testedSha b0872c87abb66dd6c3ab1c01b7574543e8b2c93b status PASS manifestSha256 52b6d6ae710fc437053299b3c990e7969d61e987861b3aafc9d9b3fbcbb90e37
packageReportSha256 c456ccd8169360e818d925ec4d497ce1472f358c167ade6dc077daf68594689a
phase combined testedSha 5a548fbdc1a826cdf253e02bfd425c39e893dc40 status PASS manifestSha256 67257a8489e11501c1096c7d571ca33514f14cca3063f6d530e4067ba9f41a25
packageReportSha256 480abc04772652f97c257d502e8274d44485b7cc5fc3249e9694ebc9a795a753
UI 1d401110e8775a52c2748e6edf4922fcddbf9a3437e03ea9dcac9cf4c8f036f3 76081 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 109
build 2
jenkinsMs 413547
jenkinsTimestampMs 1798227397692 queueMs 276556
agent agent2 startMs 1798227397886 queueToAgentMs 276750
endMs 1798227811169
main 14 JSON files and Jenkins console checked
Attempt PASS dc47cf2d012b41cfaa145995b8b476e8
Jenkins intervals [{'job': 'main', 'agent': 'agent2', 'start_ms': 1798227121829, 'end_ms': 1798227397574, 'duration_ms': 276723}, {'job': 'review', 'agent': 'agent1', 'start_ms': 1798227121829, 'end_ms': 1798227397576, 'duration_ms': 276704}, {'job': 'main', 'agent': 'agent2', 'start_ms': 1798227397886, 'end_ms': 1798227811169, 'duration_ms': 413547}] maxPerBranch 1 maxTotal 2 residual resources 0, leaked markers 0
CAPTURED 3
```

## Échec en tête

```text
Simultaneous isolation verified runner c67846ff55f44314ab36d2ef56a54673 898a8758f5e74a35a9c9a4a228c33e83
Simultaneous isolation verified app c67846ff55f44314ab36d2ef56a54673 898a8758f5e74a35a9c9a4a228c33e83
Simultaneous isolation verified browser 898a8758f5e74a35a9c9a4a228c33e83 c67846ff55f44314ab36d2ef56a54673
Sampled simultaneous pairs crossAccess 0
ORDER first [('main', 'FAILURE', 'b5bbddb2c75543eb993284b826382285'), ('main', 'SUCCESS', 'c67846ff55f44314ab36d2ef56a54673'), ('review', 'SUCCESS', '898a8758f5e74a35a9c9a4a228c33e83')]
Qualification attempt b5bbddb2c75543eb993284b826382285 main requestedSha 050347b4ede50a855f540688b632fe1390188978 Jenkins FAILURE
detectionMs 69 admissionMs 85 detectionToAdmissionMs 16
cumulativeMs 356349
phase source testedSha 050347b4ede50a855f540688b632fe1390188978 status PASS manifestSha256 4568cc28c0e9be90756fee3cfc5958a57f05342466f23a949faad56ab741126c
packageReportSha256 908a186fc9bde9bb1ff4f9bf9b529d79236b6a3edd94c9189efdb54a8e4a75a2
phase combined testedSha 0b04baa03f691d065c8b3483ff734d0d88ddc00b status FAIL manifestSha256 1e34fef4606174fbcf2739665b20bbd5fcda0efcc2503e39e3c7b6cb1136e9bc
stage package FAIL package browser checks failed
packageReportSha256 3bfe7e6a99f0f9d8f3d2da722a3f79443cd76fc9a6a26f526786a3082769fa3e
UI 386fe54484291b20852fe10807f27ac44e7cf9809d3763dd8b0b91728476ea54 82196 ms 1 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
release 7 132 failed toContainText None
caseId ea6b6d4604e8aed8837c462915e1e28621f2c3fd76b30f447447c2f3123877de durationMs 8306 steps 484 traceBytes 4836196 traceSha256 c2273e3ad57bd424fc25d7769d0ac34e0a8ae2a40da31b1cb9c35c636f2a6aa6
release 8 132 failed toContainText None
caseId 548c30c8f7f95acac483b98e491c9595ba9cc41aaef831385a591d0b889b1613 durationMs 6975 steps 76 traceBytes 2788377 traceSha256 ecfbb4672d6e679a12ac72b14e044e26ab8dbc4a3c24b01b55bb263ddd1825f2
collectionMs 79
build 2
jenkinsMs 403505
jenkinsTimestampMs 1798228093701 queueMs 260788
agent agent2 startMs 1798228093848 queueToAgentMs 260935
endMs unavailable (missing or invalid Started/Completed markers or queue)
main 14 JSON files and Jenkins console checked
Attempt REJECTED b5bbddb2c75543eb993284b826382285
Qualification attempt c67846ff55f44314ab36d2ef56a54673 main requestedSha d1e7a946657100b704ae5c35ffd34bcdabbd9fd5 Jenkins SUCCESS
detectionMs 96 admissionMs 172 detectionToAdmissionMs 76
cumulativeMs 236376
phase source testedSha d1e7a946657100b704ae5c35ffd34bcdabbd9fd5 status PASS manifestSha256 b82b75f65426e36684ba0efd889fe5218e7eeeb38db71d154550be456919a28d
packageReportSha256 c320c3649735a6510da4b5a4aec464f729a5f1f62d46c4365f498ebb57b685e6
UI 9ac3672b9f26bfffc362eebd29dbff964a9c499f300c7cf72ef3d16701766746 81802 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 84
build 1
jenkinsMs 260940
jenkinsTimestampMs 1798227832727 queueMs 8
agent agent2 startMs 1798227833466 queueToAgentMs 747
endMs 1798228093574
main 7 JSON files and Jenkins console checked
Attempt PASS c67846ff55f44314ab36d2ef56a54673
Qualification attempt 898a8758f5e74a35a9c9a4a228c33e83 review requestedSha 0854e9409932170e5866a582b8080e1b6d45e183 Jenkins SUCCESS
detectionMs 148 admissionMs 188 detectionToAdmissionMs 40
cumulativeMs 235506
phase source testedSha 0854e9409932170e5866a582b8080e1b6d45e183 status PASS manifestSha256 08de4c6045ccfaa89403be753a73913184cdfcd71a7dd3b700b3ea2d3dec01bc
packageReportSha256 7601b456044d4318024bf51ee2c4f12287d9bebe6a217e51132fcab259bac240
UI d60833eb8e1daab24e966e52b8fe4dda266b4fb86c10c1912078bc792b8e8f05 81009 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 83
build 1
jenkinsMs 260898
jenkinsTimestampMs 1798227832771 queueMs unavailable (build started before admission acknowledgement)
agent agent1 startMs 1798227833466 queueToAgentMs 694
endMs 1798228093574
review 7 JSON files and Jenkins console checked
Attempt PASS 898a8758f5e74a35a9c9a4a228c33e83
AssertionError: Qualification rejected: package browser checks failed, endMs unavailable (missing or invalid Started/Completed markers or queue), Jenkins FAILURE, Incomplete batch, repeated attempt or invalid agent occupancy
```

## Échec en fin

```text
Simultaneous isolation verified runner b8a6d5c5457f407aacaad554e787b40a 3996c3fd3e554c2ca010423215bfc1cf
Simultaneous isolation verified app 3996c3fd3e554c2ca010423215bfc1cf b8a6d5c5457f407aacaad554e787b40a
Simultaneous isolation verified browser b8a6d5c5457f407aacaad554e787b40a 3996c3fd3e554c2ca010423215bfc1cf
Sampled simultaneous pairs crossAccess 0
ORDER last [('main', 'SUCCESS', 'b8a6d5c5457f407aacaad554e787b40a'), ('review', 'SUCCESS', '3996c3fd3e554c2ca010423215bfc1cf'), ('main', 'FAILURE', '49a1d849a1ef44ba9704de90e9d70496')]
Qualification attempt b8a6d5c5457f407aacaad554e787b40a main requestedSha 2cbe5f3aa20d9a65d38fd834999cdf516638a8d6 Jenkins SUCCESS
detectionMs 97 admissionMs 179 detectionToAdmissionMs 82
cumulativeMs 222349
phase source testedSha 2cbe5f3aa20d9a65d38fd834999cdf516638a8d6 status PASS manifestSha256 850700d911e3a21930e724f9ea62669f2f9d6a5e3a003128b9344fd5cc736886
packageReportSha256 070e1bd5451a894aa55aa40c3d0f46e3f8325547264f734ce33f65e52094eb97
UI 6b732bb6049ab50749187fe6dfb228efeef9f2e972dea9affe44c907e7f7866b 78912 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 84
build 1
jenkinsMs 255129
jenkinsTimestampMs 1798228519107 queueMs 10
agent agent2 startMs 1798228519869 queueToAgentMs 772
endMs 1798228774138
main 7 JSON files and Jenkins console checked
Attempt PASS b8a6d5c5457f407aacaad554e787b40a
Qualification attempt 3996c3fd3e554c2ca010423215bfc1cf review requestedSha 8a5c31344f619a7c2d4b07e543a292ec2f7d9139 Jenkins SUCCESS
detectionMs 152 admissionMs 175 detectionToAdmissionMs 22
cumulativeMs 221942
phase source testedSha 8a5c31344f619a7c2d4b07e543a292ec2f7d9139 status PASS manifestSha256 d34ff1b5badaa73728e2d944036b785ebdca6e04a3ce284eaeed9a7d720eb8bb
packageReportSha256 ae2c933f62d9026aebe081fa280cf06e6dda12cb5696965befcf6ae25762b877
UI 9725cb5b7df0bdd19c38ba138930fabb336c8f808a4d503da625cc5530146dea 77741 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
collectionMs 79
build 1
jenkinsMs 255060
jenkinsTimestampMs 1798228519133 queueMs unavailable (build started before admission acknowledgement)
agent agent1 startMs 1798228519869 queueToAgentMs 735
endMs 1798228774074
review 7 JSON files and Jenkins console checked
Attempt PASS 3996c3fd3e554c2ca010423215bfc1cf
Qualification attempt 49a1d849a1ef44ba9704de90e9d70496 main requestedSha 7a20e11169cfbe47ffb7171a598f976ad36e18ab Jenkins FAILURE
detectionMs 76 admissionMs 91 detectionToAdmissionMs 16
cumulativeMs 346868
phase source testedSha 7a20e11169cfbe47ffb7171a598f976ad36e18ab status PASS manifestSha256 e30e3fed2ccaabebf4aa387b4cafd664ffc5929c50b43b82902e6937727c3156
packageReportSha256 972149c3ef94ad16588658fe8674fe372bf85116719cc723f2f3ef14b22faf93
phase combined testedSha 8fcdaa1abd2184dfcdfed855b3e11432f67abbbf status FAIL manifestSha256 cf1cf9aafcfe48cf590958f9eeb3265cffa4e6a9f3600044f5da0f47dd885517
stage package FAIL package browser checks failed
packageReportSha256 9c9ca5db52318c92a8198bdb76bf51cd40d23412afadef272a20a6c919095ea3
UI 1f7568f6fb7005ab2df49cba2e293752d1d61b7579326f5878185df26f49f1b1 77685 ms 1 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
release 7 132 failed toContainText None
caseId ea6b6d4604e8aed8837c462915e1e28621f2c3fd76b30f447447c2f3123877de durationMs 8063 steps 484 traceBytes 4554084 traceSha256 630350e6105499a5517a0d1930419e5a9fb2f1fb2275d2f508c0ba6b1b54eae8
release 8 132 failed toContainText None
caseId 548c30c8f7f95acac483b98e491c9595ba9cc41aaef831385a591d0b889b1613 durationMs 6971 steps 76 traceBytes 2808032 traceSha256 2be7d7fd39a65bb6114a7ed2dede4c826dac897ed2f5018c1f3adf6c1a143569
collectionMs 89
build 2
jenkinsMs 403437
jenkinsTimestampMs 1798228774263 queueMs 254965
agent agent2 startMs 1798228774426 queueToAgentMs 255128
endMs unavailable (missing or invalid Started/Completed markers or queue)
main 14 JSON files and Jenkins console checked
Attempt REJECTED 49a1d849a1ef44ba9704de90e9d70496
AssertionError: Qualification rejected: package browser checks failed, endMs unavailable (missing or invalid Started/Completed markers or queue), Jenkins FAILURE, Incomplete batch, repeated attempt or invalid agent occupancy
```

## Relecture

r6 favorable. Lecture après démontage avec retour à 80 et 120 colonnes vérifiée sans perte sur les quatre bilans. Réserve sur la portée des observations de séparation. La sonde vérifie deux conteneurs par réseau et ne vérifie pas à elle seule que les bases sont distinctes. Le contrôle complémentaire des projets témoins concerne seulement les paires échantillonnées.

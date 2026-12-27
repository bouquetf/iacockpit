# Story 027 — Audit des preuves du cycle 008, 26 décembre 2026 — NO GO

**La tâche 004 dépend désormais d’une preuve externe.** Les pièces disponibles ont été exploitées. Elles ne donnent pas le nombre de traitements prévu par fichier et règle, ni la tentative ayant produit chaque résultat XML. La comparaison IDE reste bloquée. Les cinq comparaisons du travail stabilisé et la qualification du build combiné manquent. Aucune promotion.

[Story](../../story.md) · [Conception](../../conception.md) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Plan 008](../../cycles/008/plan.json) · [Registre](../../cycles/008/missions.json) · [Édition précédente](../2026-12-25-2344-97325e7/index.md)

## Apport du cycle 008

L’[étude du coordinateur](../../cycles/008/task-004.md) du 25 décembre, 23 h 52 à 23 h 57, complète les [témoins 007](../../cycles/007/task-004.md). Étude terminée, [qualification 003 suspendue](../../cycles/008/task-003.md). Les relecteurs v8 disposent du reçu expurgé. Ils n’ont ni ouvert les pièces privées ni répété l’expérience.

| Vérification sur copies privées | Observation | Portée |
|---|---|---|
| Catalogues IntelliJ IU-263.9005.84 et filtres | 2 706 règles identiques dont 2 008 activées. 13 passages fichier de chaque côté. Sur web/package.json, 11 des 21 règles locales activées explicitement JSON parmi 28 règles observées. | L’intersection des catalogues et des fins ne prouve ni applicabilité ni multiplicité. |
| Neuf entrées SEVERE par côté | Quatre concernent Subversion incompatible, cinq des descriptions manquantes pour 17 règles actives rattachées à des extensions chargées. JavaScript et CSS chargés. | Aucune preuve d’exécution exhaustive. Les seize chemins filtrés restent sans exemption. |
| Précontrôle Python 3.13.7 sur PackageJsonMismatchedDependency, XML identiques, SHA-256 préfixé 11ee8ed625c986 | Avec une occurrence supposée par côté, les compteurs 1/1 donnent 0 et 21 avertissements inchangés. Pour 0/0 et 1/2, le précontrôle signale l’incomplétude et tools/diagnostics.py renvoie 2 puis 2. | Révision du témoin 074c8d215351a4f2e4d412e155ff2ed53ff906c1. Le comparateur lit complete, sans examiner les traces. L’hypothèse d’une occurrence ne s’étend pas au projet. |
| docs/workflow-dev.html, extensions constantes | 35 puis 39 fins GLOBAL_SIMPLE. Quatre événements intercalés, dont CssUnusedSymbol à −1. Deux blocs de 293 fins LOCAL de chaque côté. Trois résultats XML présents une fois puis deux, pour CssNonIntegerLengthInPixels, GrazieInspection et GrazieStyle. | Selon javap JDK 25, les deux derniers champs sont durée et thread. −1 indique une collection indisponible. Une reprise partielle reste hypothétique. Conserver le code 1 du témoin CSS sans le classer comme régression du produit. |

Obtenir une méthode justifiée ou une équivalence approuvée pour la même révision, puis rapprocher automatiquement les nouvelles pièces avant toute attestation. Une nouvelle collecte complète demande aussi une revue de l’isolement et un mandat distinct. Aucun intérêt à répéter les retraits ou l’analyse des mêmes catalogues.

## Périmètre

Audit complet unique v8 dans ., branche story/027-evidence. Base explicite, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. Git status, diff local et diff depuis la base concordent sur 20 fichiers modifiés (+2676, −181), sans suppression ni renommage. Au départ 150 fichiers non suivis, dont 142 documents de la story et huit ajouts CI. Aucun fichier étranger ou généré identifié dans le diff. SHA-256 des 28 fichiers produit et guides (chemins triés, chacun suivi de NUL et du digest binaire des octets locaux) `1bf57a838a9bb60123f3535c254d7e97cce1adc100deefd3067390906b7ee70b`, identique à 23 h 44. Les tableaux historiques ci-dessous reprennent donc les résultats de l’édition précédente, avec leurs limites. L’empreinte globale des diagnostics change avec les documents.

À 00 h 01 min 49, inventaire en Python -B à partir de git ls-tree -r --name-only HEAD et git ls-files --cached --others --exclude-standard via ci.review.coverage, code 0. 1 630 puis 1 780 chemins, dont 68 attendus par javac et Checkstyle, 39 par TypeScript et 27 par ESLint de chaque côté. IDE 460 puis 492. Les 32 ajouts sont huit fichiers CI et 24 JSON de suivi. Dans le diff, 50 chemins IDE dont 26 exécutables ou de configuration hors dossier de story. Recalculer au gel. Ces nombres ne mesurent aucune inspection.

- Source, snapshot, client, broker, Jenkins et registre SQLite v4 vers v5 partagent cible et version du pipeline. Six suites CI, ci/README.md et docs/guides/workflow.md. Inclure impérativement ci/promotion.py, review.py, qualification_metrics.py, qualify_probe.py, runner/browser.py, runner/browser.config.cjs, runner/release.test.ts et runner/reporter.cjs. Sans ces ajouts, ci/isolation.py:228 ne pourrait pas lancer le contrôle du paquet.
- ProjectDetail.tsx:95 consomme ProjectEditor.tsx. La modification et web/tests/project-editor.test.tsx concernent le retour du focus après mutation. Contrat PATCH inchangé, aucun exemple HTTP requis.

## Critères et couverture

Les renvois dans ci/ identifient les assertions existantes. Les résultats des suites sont agrégés. Aucun succès individuel déduit d’un nom de test. [Reçu du cycle 006](../../cycles/006/task-007.md) et [preuves antérieures](../2026-12-25-2134-97325e7/index.md).

| Critère | Action et résultat obligatoire | Preuve et limite |
|---|---|---|
| C1 | Sur build terminal vert, refuser le rapport d’un autre build et lier la décision au pipeline. | promotion.py:52–66,149–166 et test_broker.py:1643,2103. Reçus et refus documentés, décision réelle B05 en attente. |
| C2 | Figer la cible, combiner, tracer parents cible/source et SHA testé, bloquer le conflit. | snapshot.py:151–189 et test_broker.py:831,843,1060. Deux main/2 combinés b9ee7bd9 et 61f99f02. Parents historiques pour dafc90e1, 8a880227 et c59585b8. Avance rapide avec source réutilisée et liste de parents vide selon conception. |
| C3 | Sur le paquet isolé, refuser puis réessayer la modification, conserver brouillon et focus, incrémenter une fois. | runner/release.test.ts:97–173, web/src/components/ProjectEditor.tsx:40–75 et web/tests/project-editor.test.tsx:48. Preuve synthétique, vérification B03 et inspections D01 requises. |
| C4 | Sur manifeste complet, relire critère, commande, résultat, durée, empreinte et versions. Refuser un rapport remplacé. | evidence.py:358–409 et test_broker.py:644,1856,2134. Substitutions historiques. Rapprochement final B05. |
| C5 | Après échec et correction, distinguer échec, blocage et exemption motivée sans divulguer le contenu brut. | evidence.py:624–661, review.py:118–124 et test_broker.py:1664,2235. Consultation partielle. Relecture exhaustive à 80 et 120 colonnes B05. |
| C6 | Interdire cycle, dépendance interdite, accès direct et inspection manquante. | promotion.py:34–49,69–91 et test_broker.py:2134,2170. Trois refus architecturaux historiques. Couverture IDE incomplète D01 et B04. |
| C7 | Sans hook ni SonarQube, comparer au parent cible, refuser nouvelle alerte faible et aggravation, accepter déplacement exact. | review.py:132–148 et test_broker.py:2191. Témoins partiels B04. Le suivi #059 intervient après intégration. |

Compléments proposés par qa_couverture, sans écriture de test dans cet audit.

- C1 et C2, test_broker.py:2103–2132 simule la requête. Vérifier la décision avec Jenkins authentifié, accord réel et références à jour, puis exiger BLOCKED après déplacement de la cible. Un double ne valide pas l’authentification.
- C3, observer le premier 503 différé indépendamment des deux refus précédents de runner/release.test.ts:97–170. Exiger un seul PATCH, révision intacte et focus conservé ou restauré. Pendant attente, alerte et dialogue, mesurer contraste et débordement à 320 px. En cas de conflit 412 projet, aucun PATCH automatique après GET réussi ou indisponible.
- C4 et C5, comparer SHA, verdicts et largeur sans marqueur sur archives d’échec puis de correction à 80 et 120 colonnes après nettoyage. Les doubles de test_broker.py:1664–1686 ne suffisent pas.
- C6 et C7, sur parent et candidat combiné injecter un signal faible puis retirer une inspection obligatoire dans un essai distinct. Attendre FAIL puis BLOCKED. La couverture du candidat doit être vérifiée avant tout accord.

La revue de couverture v7 confirme les assertions de test_broker.py:843–884,1038–1089,1513 sur conflit, reprise et nettoyage ainsi que le refus anonyme testé dans test_cluster.py:269. Le 412 de web/tests/e2e/ui.test.ts:801–806 concerne le transfert d’une action. Il ne couvre pas le 412 du projet. Les actions restantes relèvent des quatre contrôles existants. Avant revue humaine, automatiser sur copies autorisées les états d’attente et d’erreur à 320 px et le refus d’un inventaire incomplet, notamment quand il manque une occurrence sur deux. Comparer à titre complémentaire 59 999 et 60 000 ms à mesures constantes, avec PASS puis FAIL sur données synthétiques complètes.

## Exécutions et seuils

Rapports historiques du coordinateur au cycle 005, commandes depuis la racine, sur données synthétiques. Python 3.13.7, JDK 25, Gradle 9.9.4, Quarkus 3.40.2, Node 22.20.0, npm 10.9.3 et PostgreSQL 17. Images par empreinte dans le [reçu 005](../../cycles/005/task-005.md). Aucune nouvelle exécution de suite, inspection, Docker, navigateur ou élévation par v8. Les tests de qualification reposent sur des révisions synthétiques successives. Aucun SHA de livraison ni test Jenkins distant. Les six étapes de la sonde incluent tests Java, contrat et packaging, sans détail des compteurs Java dans les reçus de ce cycle. Les sauts ne sont pas ventilés. [Reçu du focus](../../cycles/005/task-005.md) et [reçu de la sonde](../../cycles/005/task-006.md).

| Contrôle | Code | Observations |
|---|---|---|
| Copie isolée npm.cmd --prefix web ci --offline --no-audit --no-fund, puis tests ciblés project-editor | Installation réussie, test 1 puis 0 | 452 paquets. Annulation, refus implicite et déplacement externe en échec avant correction, puis 11/11 verts sans avertissement act. |
| npm.cmd --prefix web test, run check et run lint | 0 | 80 tests dans neuf fichiers en 5,86 s, typage et lint verts. |
| python -B -m unittest ci.test_runner | 0 | Neuf tests, 1,306 s. Recouvrement avec le complément ci-dessous. |
| python -B -m ci.qualify_probe 04899cdbe76bc9979e92899de53a6d00fba1737f --copies 2 puis option --concurrency | 0 et 0 | Deux copies et trois tentatives en concurrence. Dernier témoin submit B07, avant la reprise de la sonde B08. |
| python -B -m unittest ci.test_build ci.test_broker | 0 | 90 tests en 2543,853 s. Pièces, interruption, délai, saturation et refus. |
| python -B -m unittest ci.test_ci ci.test_runner ci.test_python_checks ci.test_cluster | 0 | 52 tests en 240,221 s. Nombre de sauts inconnu. |
| python -B -m ci.qualify_probe ae27119b5a199db60007cee58d27a8a63dfbbeb8 --concurrency | 0, 0, 1 et 1 | Deux piles saines, puis deux injections contrôlées d'un message différent à 320 px. Trois bilans par lot, dont deux PASS et un REJECTED pour chaque injection, échec en premier puis dernier. Cas 7 et 8 et empreintes des traces disponibles. |
| python -B -m unittest ci.test_broker.QualificationBatchTests | 0 | Cycle 006. Huit tests en 1,921 s, inclus dans la suite suivante. |
| python -B -m unittest ci.test_broker ci.test_build | 0 | Cycle 006. 94 tests en 2543,174 s. |
| python -B -m ci.qualify_probe a13e18444f906ade1f9fdebdc39076ca40c94554 --concurrency | 0 et 0 | Cycle 006. Deux piles froides, chacune avec deux passages source seuls et un passage source puis combinaison. Six succès, mesures individuelles et empreintes des rapports dans [007](../../cycles/006/task-007.md). |

| Seuil requis | Observations et décision |
|---|---|
| N1, C1–C5 | [Substitutions](../../cycles/004/focus.md) de 46 champs et 12 rapports, [échange](../../cycles/004/complement.md) de paquets et rapports verts sans recalcul des empreintes refusés. Cycle 006, séparation échantillonnée runner, application et navigateur, aucun accès croisé ou marqueur divulgué signalé, inventaire final vide. [Quatre bilans 005](../../cycles/005/task-006.md) lisibles après démontage avec retour à la ligne. Relecture exhaustive du paquet final après nettoyage à 80 et 120 colonnes et revue authentifiée manquantes. |
| N2, C6–C7 | [Trois refus architecturaux](../../cycles/003/qualification.md) sur quatre attendus au total. [Combinaisons 004](../../cycles/004/combinaisons.md), signal faible sur weak, déplacement stable et aggravation sur profil témoin. 446/462 chemins IDE par projet et trois BLOCKED sans revue. Décision non démontrée. |
| N3, C3 | Sur les six paquets sains du cycle 006, 47 cas et 14 contrôles axe chacun, zéro violation, analyse incomplète ou trace manquante dans les bilans. Les états intermédiaires restent partiellement couverts. Voir limites UI. |
| N4, C1–C2 | Deux piles froides consécutives, trois demandes sur deux branches avec reprise. Détection 61–158 ms sous 60 s, admission 95–184 ms, collecte exploratoire 56–102 ms, phases cumulées 232911–355500 ms et Jenkins 268955–411665 ms sous 1800000 ms. Un agent par branche et deux au total. Les injections historiques du cycle 005 restent sans marqueur de fin complet. |

Quotas par runner de 4 CPU, 8 Gio et 10 Gio temporaires. Maximum échantillonné 2874085376 octets et 863340 Kio temporaires. Pas maximal observé 3,28 s. Pas de garantie de purge du cache hôte ni d’absence de pics entre lectures. Surveiller les files, la durée de collecte et la saturation jusqu’à la fin des essais. [Mesures individuelles](../../cycles/006/task-007.md).

## Parcours UI

Sur reçus des cycles 005 puis 006, Chromium isolé, Playwright 1.66.1, axe et adaptateur 4.14.1. Clavier et pointeur à 1280 × 800, 390 × 800, 320 × 800 et 640 × 400 pixels CSS avec facteur 2 pour le dernier. Aucune nouvelle session graphique, aucun DOM brut, results.json ou html/index.html général relu par les agents. Les reçus ne remplacent pas une vérification humaine. La pile validate-ui.ps1 reconstruit localement et son injection CDI diffère du refus simulé via le navigateur sur le paquet Jenkins. Aucune certification WCAG.

| Écran, état et saisie | Étapes et attendu | Résultat et preuve |
|---|---|---|
| Projet A, clavier et pointeur | Sélectionner, modifier, annuler puis rouvrir. Sur description vide puis remplie, déclencher un PATCH 503 immédiat puis retenu 300 ms. Conserver saisie, révision, alerte et focus visible sur Save Project, respecter le déplacement volontaire vers Action Title. | Vérifié sur paquets synthétiques, refus réseau simulé. runner/release.test.ts:65–173 contrôle commande active et rectangle avant toute nouvelle tabulation. [Contre-épreuve](../../cycles/005/task-005.md) sur d712a91b, ordre des descriptions inversé, 16/16 retours après refus. |
| Projet A, nouvelle tentative, double clic au pointeur | Un seul PATCH de reprise, une révision, Project saved. et focus Edit Project. | Vérifié sur les lots sains, 16/16 retours après succès sur la contre-épreuve. Le témoin edit après annulation peut refléter une ouverture antérieure. Le contrôle direct du focus et du rectangle reste indépendant. |
| Action, conflit et liaison, clavier et pointeur | Conserver le brouillon, confirmer le remplacement, vérifier son absence dans B avant liaison puis sa présence, actualiser et resélectionner A. | Suites vertes agrégées, release.test.ts:175–230 et web/tests/e2e/workflow.test.ts:417–435. Persistance sur stockage jetable après resélection, restauration automatique non démontrée. Listes vides simulées distinctes des données persistées. |
| Projet A, formulaire en erreur | Vérifier contraste, visibilité sans masquage, Tab et Maj+Tab, annonces, accès sans survol et zoom natif à 200 %. | B03 bloqué. Les audits release à l'issue du parcours ne couvrent pas cet état. 16 analyses complémentaires de color-contrast incomplètes sur #edit-description, emptyValue ou elmPartiallyObscured. Aucune violation confirmée. Zéro analyse incomplète dans les bilans normaux du cycle 006 ne tranche pas ce point. Examiner la description renseignée et le rendu réel avec lecteur d'écran. |

La [procédure](../../cycles/003/validation-manuelle.md) donne accès aux archives pendant au plus 30 minutes. Prévoir après les automatismes une session graphique isolée servant le même paquet. Les installations des essais sont fermées. Le 412 projet simulé dans web/tests/components.test.tsx:319–336 et le conflit d'action réel ne vérifient pas ensemble les effets d'une mise à jour concurrente du projet dans le navigateur. En complément, vérifier sur description renseignée le 412 projet, GET réussi ou indisponible, alerte, Tab puis retour, annulation et réouverture.

## Conception et compatibilité

- SRP et DIP. La CLI délègue à promotion.py:100–157 la vérification des archives et de Jenkins. review.py:110–148 réutilise diagnostics.classify. Le focus reste local à React. La séparation admission, ordonnancement et décision respecte l’ADR 002. L’index SQLite v5 suit le [complément de conception](../../conception.md) qui reste à harmoniser avec l’ADR.
- OCP, DRY et KISS. L’ordre des six étapes est répété dans jenkins/Jenkinsfile:22–25. En cas d’évolution, dériver les noms préfixés de la première liste et préserver le contrôle indépendant de test_build.py:1024–1026. Le seuil des quatre contrôles de passerelle est dupliqué dans isolation.py:213 et promotion.py:82. Conserver les témoins à trois et quatre contrôles si le seuil change.
- LSP, ISP et YAGNI. Aucune nouvelle hiérarchie substituable. runner/browser.py:119–140 vérifie le contrat consommé par la promotion sans lancer Chromium. Aucune abstraction spéculative coûteuse relevée. Les importations mutuelles de qualify_probe.py et qualification_metrics.py pour l’affichage restent un point de maintenance.
- Compatibilité. Drainer les travaux avant la mise à niveau coordonnée de six à huit paramètres, l’ancien contrôleur étant refusé (client.py:10–15, jenkins/init.groovy:74 et test_broker.py:1949–1953). Une archive sans manifeste bloque la migration avant modification. Le même SHA sans cible reste dédupliqué en v5. L’archive 026 reste lisible et inéligible, utiliser `retry <id>` pour obtenir une preuve 027 (test_ci.py:260–314 et test_broker.py:2247–2266). Le JSON status expose trois champs de plus, pipeline, target_ref et target_sha. Aucun consommateur fermé identifié, aucune migration Flyway.

- Robustesse. La transaction immédiate protège migration et réservation (registry.py:73–94,124–154). Une réservation précède le POST. Vérifier en complément la perte d’accusé sous huit admissions simultanées suivie d’une réconciliation unique et une interruption juste après suppression de l’index v4 avec reprise intacte. Le rejeu explicite conserve la cible initiale. La relecture des pointes clôt la décision (promotion.py:143–165).
- Confidentialité et intégrité. Le courtier vérifie tentative, build, dépôt et paramètres Jenkins (broker.py:51–66). Les marqueurs et rapports sont contrôlés par test_build.py:895–920. Un marqueur encodé compléterait la recherche littérale. L’identifiant du navigateur est relu depuis le rapport après vérification de forme (promotion.py:128–130). Vérifier les images immuables approuvées indépendamment de la configuration du candidat (ci/README.md:195–197). Aucun nouveau verrou de dépendance, aucune vérification externe.

- Performance estimée. En migration, une lecture SQL par archive sous verrou d’écriture. En réconciliation, pour J jobs, P tentatives, B builds au total et Q éléments en file, compter 1+J requêtes HTTP, mémoire O(P+B+Q) et jusqu’à O(P×(B+Q)) comparaisons (registry.py:21–32,73–93,172–179 et client.py:78,106–126). Le second passage peut porter le nombre d’étapes de six à douze. Le focus React n’ajoute aucune requête. Mesurer à 100, 1 000 et 10 000 builds simulés les octets reçus, la mémoire et le p95 avant d’envisager une pagination. Attente Jenkins maximale observée de 278,55 s. Superviser les admissions à partir de 60 s, les traces absentes et la saturation. Ces pistes de maintenance n’introduisent aucun seuil supplémentaire.

### Compléments de la revue v7

- Le contrôle avant liaison est absent du scénario release pris isolément. Il existe dans web/tests/e2e/workflow.test.ts:417–435, inclus par ci/runner/browser.config.cjs:5 et ci/runner/browser.py:47–58. Cette vérification couvre l’absence puis la présence après confirmation. Ne pas dupliquer une tâche pour cette hypothèse. Vérifier séparément la redistribution pendant les étapes intermédiaires.
- L’import de report_peaks et sample_runner depuis test_build.py dans qualification_metrics.py:18 charge les tests pour les mesures. Les tests appellent aussi les métriques. Déplacer ces deux fonctions vers le module de mesures si la dépendance gêne l’exploitation. Ce point de maintenance et la duplication de l’ordre des étapes Jenkins ne bloquent pas cette qualification.
- L’accès à une tentative charge H lignes pour H tentatives (ci/evidence.py:680 et ci/registry.py:122). Pour la promotion, trois vérifications des références et deux lectures de chaque paquet, jusqu’à 512 Mio pour deux passages (ci/promotion.py:105–154 et ci/evidence.py:499–500). Estimations à confronter à la supervision, sans supprimer les contrôles de fraîcheur.
- Revoir les droits sur le registre et les exports reviews/ côté hôte. Leur origine et l’identité du relecteur supposent un canal distinct contrôlé. Aucune vérification effective de ces droits par v8. Vérifier l’absence de faux succès après une interruption avant nettoyage et deux redémarrages. Le seuil de détection de 60 000 ms est déjà testé dans ci/test_broker.py:2214–2216.

## Diagnostics statiques

Le [plan](../../cycles/008/plan.json) fixe regressions-v1. Résultats historiques du cycle 005 uniquement. Les codes, compteurs et classes du travail après la tâche 007 sont inconnus pour les cinq outils. [Collecte du coordinateur](../../cycles/005/task-004.md) du 25 décembre, 21 h 11 à 21 h 20, sur deux copies privées contrôlées avant et après. Base et HEAD indiqués plus haut. SHA-256 de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` (1630 fichiers), travail local incluant les huit ajouts CI `61414e1304ca21aeb0c5e76d6cf48784a6fa2bd8cd6a8579c32120632d106f8c` (1735 fichiers). Les documents ultérieurs changent l'empreinte globale. Ne pas réattribuer ces mesures au prochain candidat.

Commandes depuis la racine, Python 3.13.7. `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` puis comparaison de chaque paire privée avec le même outil et la même cible, en remplaçant --snapshot par les deux chemins. Codes de comparaison et compteurs erreurs/avertissements/faibles, puis classes new/worsened/unchanged/improved/resolved. Codes individuels des analyseurs et empreintes des configurations inconnus sauf indication. Seuil ESLint zéro (web/package.json:9–13). Avertissements de configuration Gradle non ventilés. Les totaux IntelliJ par gravité ci-dessous résultent du tri exploratoire et ne valent pas classement officiel.

| Outil, version et méthode | Couverture référence et candidat | Compteurs référence puis candidat | Code et classes |
|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 compileJava et compileTestJava | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| TypeScript 5.9.3, tsc --noEmit --listFiles | 39/39 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| ESLint 10.17.0, eslint . au format JSON | 27/27 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| IntelliJ IU-263.9005.84, inspect.bat Project Default sur racines, sorties 0 et 0 | 444/460 puis 467/483 | 20/127/142 puis 32/151/245 classables | 2, ?/?/?/?/? |

Temurin 25 et caches séparés. Contrôles supplémentaires de verifyModules, verifyRunnerStage, Vite et projection de release.test.ts vers web/tests pour typage et lint (codes 0 de la projection). Seize fichiers IDE sans preuve explicite de couverture de chaque côté (8 XML .idea, 6 scripts Kotlin, verrou npm et OutageAuthorizationService.java). Indexation et plugins à attester. GRAMMAR_ERROR 21 puis 20 et STYLE_SUGGESTION 1 puis 1 non classés. Rapprochement exploratoire de 141 ajouts (12 SQL, 25 avertissements, 104 faibles), 287 stables (20 erreurs, 126 avertissements, 141 faibles), deux retraits (un avertissement et un faible), aucune variation de gravité appariée. Vérifier notamment le modèle SQL PostgreSQL face au registre SQLite, les types et variables potentiellement non affectées signalés dans le reçu. Aucune correction déduite avant couverture et revue des gravités. La lecture des gardes par qa_statique ne démontre aucun chemin sans affectation sur les sept signaux. Le sondage linguistique de v8 complète celui de v7 sur les ajouts exécutables, tests et commentaires.

`python -B tools/validation_summary.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --full` avec un --reports par paire dans l'ordre du tableau. Quatre paires seules, code 0. Cinq paires, code 2, pending, wait sans jeton, quatre appels, zéro réemploi, une attente. Aucune promotion. Aucune relance de la comparaison. Cet audit examine les preuves nouvelles depuis l’édition de 23 h 44. Suspendre la reprise D01 jusqu'à preuve nouvelle, renouveler les cinq paires après stabilisation.

La [revue automatique 006](../../cycles/006/revue-004.md) confirme neuf activités de découverte et six d’indexation terminées par copie et des listes de plugins concordantes. Seize chemins restent sans preuve par côté. Les niveaux Grazie natifs ne sont pas redéfinis dans le profil. Le contrôle des huit avertissements de typage supplémentaires et des sept affectations ne démontre aucun défaut d’exécution. Deux témoins SQLite 3.50.4 en mémoire passent de v4 à v5 puis v4 sans erreur d’intégrité malgré les douze erreurs supplémentaires du modèle PostgreSQL. Ces éléments ne justifient aucun retrait ni reclassement. Les compteurs exploratoires restent hors tableau des corrections.

## Reçu des missions v8

Du 25 décembre à 23 h 59 au 26 décembre, heure locale, révision indiquée plus haut. Lecteurs distincts sans historique, deux au maximum en parallèle avec v8. Identifiants préfixés v8 suivis du rôle sans qa_, suffixe 2 pour la vérification UI. Temps ci-dessous arrondis à la minute, plafond de cinq minutes par mission spécialisée et de 22 minutes pour v8. Modèle individuel et coûts non communiqués. Git en lecture, PowerShell, recherches locales et Python pour inventaires et contrôles documentaires. Registre contrôlé avant lancement par `python -B tools/workflow.py --missions docs/stories/027/cycles/008/missions.json`, code 0.

| Vague | Missions et fenêtres | Avis |
|---|---|---|
| 1 | perimetre et metier 23 h 59–00 h 01 | Empreinte concordante et sept critères rapprochés. Risque si l’export omet les huit ajouts CI. |
| 2 | navigation et accessibilite 00 h 01–02 | Isoler le premier 503 différé, le 412 projet, le transfert de contexte et les états intermédiaires à 320 px. |
| 2 | regression 00 h 02–04 et architecture 00 h 02–04 | Aucun nouvel écart bloquant. Contrôleur 026 refusé par le courtier 027. Actualiser les lecteurs stricts de status et de manifestes avant publication v3. Les améliorations de conception citées restent secondaires. |
| 2 | robustesse 00 h 04–05 et securite 00 h 04–06 | N1 partiel. Surveiller la perte d’accusé et l’interruption de migration, les bases isolées, les images de confiance et les droits des relecteurs. Vérifier les archives après démontage dans B05. |
| 2 | performance 00 h 05–07 | N4 conforme sur les deux lots sains. Les maxima de file et d’attente de l’agent sont respectivement 278 550 et 278 738 ms. Le coût de rapprochement à grande échelle reste estimé. |
| 3 | couverture 00 h 07–08 | C1 à C7 partiels. Après migration et perte d’accusé, vérifier un seul POST, l’historique 026 et la cible 027. Après passage de A à B, libérer la réponse de A et contrôler le focus et les valeurs de B. Compléter les échanges de paquets sur duplicatas avec recalcul local du condensat. |
| 4 | statique 00 h 08–09 | D01 bloqué, inventaires confirmés. Aucun écart linguistique relevé par sondage sur code, tests et commentaires. |
| 4 | execution 00 h 09–10 et nonfunctional 00 h 09–11 | Reçus 005 et 006 recoupés. Compteurs Java et ventilation des sauts ou du cache indisponibles. ci/test_broker.py:126 conditionne un test à Windows. N1 partiel, N2 bloqué, N3 automatique et N4 conformes sur copies saines. |
| 4 | navigation2 et accessibilite2 00 h 10–11 | Sur reçus, même limite pour le premier 503 différé, le 412 projet, le contexte A/B et le contraste. La suite prouve la persistance après resélection. |
| 6 | trace et governance vers 00 h 12 | Même périmètre et quatre causes toujours ouvertes depuis 006 et 007. Aucun dépassement de mandat identifié. |
| 6 | synthese vers 00 h 13 | NO GO pour D01, B03, B04 et B05. Aucun défaut produit nouveau démontré. |

Les deux missions UI de vérification ont été confiées à de nouveaux lecteurs ayant reçu les scénarios préparés. Aucun accès au navigateur, à Docker, aux inspections ou aux suites dans cette passe. Les états intermédiaires demandent encore une vérification sur le même paquet. Repères WCAG à examiner pour B03, 1.4.3 et 1.4.10 pour contraste et redistribution, 2.4.3, 2.4.7 et 2.4.11 pour focus et 4.1.3 pour annonces. Le passage de A à B pendant la mutation est un complément proposé. Les suggestions de maintenance n’élargissent pas les seuils.

Le coordinateur a complété la revue linguistique par un filtre de caractères et mots français courants sur les 3 954 lignes ajoutées de code et tests, ajouts hors Git compris, sans correspondance. Ce filtre ne certifie pas la langue à lui seul. Aucun fichier produit touché. Aucune vague 5 en audit.

L’avis qa_governance confirme la séparation de d8, i48 et r48 et la première tentative inscrite après 007. Le chemin preflight.md réservé n’a pas été utilisé. Le registre contrôle les déclarations, sans établir techniquement les droits effectifs, tous les appels externes ni les coûts. Contrôle du registre à 00 h 13 min 49 avant adoption du verdict, code 0. Vérification du diff et de l’index Git, codes 0. Notifications Git de conversion ultérieure LF vers CRLF sur ci/evidence.py et ci/test_build.py, distinctes des diagnostics applicatifs.

## Rapprochement et fiches ouvertes

B01 et B02 clos au cycle 002. G01 historique, accès réservés au coordinateur. R01, B06 et R02 résolus selon l’[audit 003](../2026-12-25-1034-97325e7/index.md), B07 et B08 selon l’[audit 005](../2026-12-25-2134-97325e7/index.md). Non revérifiés exhaustivement ici. Aucun indice de récidive.

[R03](../2026-12-25-2134-97325e7/R03.md) confirmé puis résolu sur le cas caractérisé dans [007](../../cycles/006/task-007.md). Avec un début d’agent à 101 s et un accusé à 101,2 s, seuls les deux intervalles main étaient conservés. Depuis qualification_metrics.py:195–233, les deux attentes indisponibles sont motivées, l’intervalle review reste compté et le pic atteint deux. Les assertions de test_broker.py:580–624 couvrent les trois succès et le refus des marqueurs absents ou incohérents et des chevauchements. Cas simulé, absent des six essais réels du cycle. Transmettre à story-docs la différence entre les deux attentes lors d’une livraison réussie.

- Blocage externe : oui
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | Aucun | Comparer les cinq paires locales stabilisées |
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Attester parcours et mesures du paquet final |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Prouver la décision sur comparaison complète |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md) | Authentifier la revue et la décision sur le même build |

Les prérequis du tableau concernent la qualification finale. Le plan du cycle 008 reste figé. Aucun redémarrage de cycle ni nouvelle tentative implicite.

## Ordre des actions

1. **D01 attend une preuve extérieure.** La recherche dans les pièces disponibles est terminée. Sans données nouvelles sur les traitements attendus ou justification équivalente, suspendre toute nouvelle collecte. L’étape disponible dans le graphe reste 004, sans exécution automatique possible sur les mêmes pièces.
2. **Contrôles automatisables avant les attestations.** Dans un mandat ultérieur et dès que les ressources correspondantes sont autorisées, effectuer les contrôles indépendants sur copies synthétiques. Couvrir attente, erreur et changement de projet pour B03, préparer les inventaires et témoins B04, vérifier les refus et les sorties CLI de B05. Ne pas répéter les campagnes historiques à l’identique. Les contrôles sur le paquet exact dépendent de sa disponibilité et l’accès à une pile jetable de la revue préalable de l’isolement.
3. **Après D01**, terminer les contrôles automatisés et mesures sur le paquet et la combinaison du même build. Vérifier les preuves liées à ce build avant la revue humaine du rendu et des pièces originales. Obtenir l’avis indépendant par canal distinct, puis vérifier la décision authentifiée et les refus dépendant de cet accord, sans déploiement.

Après preuve nouvelle et mandat distinct, commande documentaire de reprise de la seule fiche D01, `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-26-0014-97325e7/D01.md`. Limiter cette reprise à la vérification des preuves. Ce dossier n’autorise aucune correction de code, exécution de tâche ni boucle.

## Conversion en tâches

Le contrôle initial de validation-tasks-fr du 26 décembre à 00 h 14 min 08 a rendu 0. Le mandat v8planification a été vérifié avant lancement. De 00 h 14 à 00 h 15 environ, un seul rédacteur a actualisé les prompts ouverts avec les nouvelles fiches, les constats et les conditions de reprise. Aucun travail créé, clos ou lancé. Aucun exemple HTTP nécessaire, contrat inchangé. Les tâches terminées 001, 002, 005, 006 et 007 et le plan figé de 008 restent intacts. Les empreintes des deux prompts actualisés diffèrent de celles du plan.

| Tâche | Origine | Fiches | Après | Responsable et relecture |
|---|---|---|---|---|
| 004 | Réemploi | D01 | 005, 006 et 007 terminées | fix_outillage et qa_statique |
| 003 | Réemploi | B03 et B04 puis B05 | 002 terminée et 004 | story_realisation et qa_nonfunctional |

À 00 h 15 min 46 depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-26-0014-97325e7/index.md --strict` et `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` retournent 0. Quatre fiches attribuées, ordre 004 puis 003 sans cycle, prochain numéro 008. Seule 004 est disponible dans le graphe. Son exécution reste suspendue à la preuve externe. Les 118 liens des sept documents ont une cible locale. Profils et options CLI présents, modules et test ciblé retrouvés en lecture statique. Ces contrôles documentaires ne valent aucune exécution des commandes de qualification.

Registre valide. Écritures de la passe limitées au registre, à cette édition de cinq pièces et aux deux prompts. Fin vers 00 h 16, environ 17 minutes. Aucune correction, boucle, modification Git en écriture ou publication.

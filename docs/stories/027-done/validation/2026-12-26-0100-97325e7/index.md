# Story 027 — Audit des preuves du cycle 009, 26 décembre 2026 — NO GO

**La tâche 008 fournit le moyen de vérifier une équivalence. La décision indépendante manque.** La préparation du dossier a identifié 444 puis 482 chemins sans pièce et seize compléments incomplets par côté. Le refus sans approbation était attendu. Il protège la décision mais ne qualifie aucun build. Aucune promotion.

[Story](../../story.md) · [Conception](../../conception.md) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Plan 009](../../cycles/009/plan.json) · [Registre](../../cycles/009/missions.json) · [Édition précédente](../2026-12-26-0014-97325e7/index.md)

## Apport du cycle 009

[Reçu de 008](../../cycles/009/task-008.md) · [Pièces encore nécessaires](../../cycles/009/task-004.md) · [Qualification suspendue](../../cycles/009/task-003.md) · [Procédure](../../../../guides/workflow.md#préparer-et-vérifier-une-équivalence-dinspection-jetbrains)

Le coordinateur a travaillé sur copies privées jetables, Python 3.13.7 depuis la racine. Après le premier échec d’une assertion de commande sur 37 cas, puis 37 et 63 succès, un renommage modifié a révélé une divergence entre lecteurs. La reprise unique vérifie l’identité des classements détaillés, y compris si leurs totaux coïncident (tools/inspection_equivalence.py:61–74). Le lecteur CI et la promotion restent inchangés.

| Commande ou pièce | Code | Portée |
|---|---|---|
| python -B -m unittest ci.test_ci.MonitorTest ci.test_broker.PromotionTests | 0 | 39 en 22,452 s avant la reprise de l’adaptateur. |
| python -B -m unittest tools.test_inspection_equivalence tools.test_diagnostics tools.test_validation_summary | 0 | 41 en 130,486 s avec tools dans PYTHONPATH. |
| python -B -m unittest discover -s tools | 0 | 67 en 120,396 s sans ajout au chemin Python. |
| python -I -B -m unittest discover -s tools -p test_inspection_equivalence.py | 0 | 17 en 39,581 s. Les trois suites se recouvrent. |
| À 00 h 47, python -B -m tools.inspection_equivalence prepare puis verify sur le brouillon non approuvé | 0 puis 2 | Inventaire 460 puis 498. Aucune sortie de qualification. 8 XML, verrou npm, 6 scripts Kotlin via PSI 2.4.10 et une source Java via JavacTask.parse JDK 25.0.5.1 par côté. 1 672 puis 1 135 ms. Les témoins invalides sont détectés. Typage et couverture des règles non démontrés. |

Les empreintes au seul instant de l’essai sont `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` et `7b6681553604494fc2589fb9055be67aec3904c056449209e7b769825d55774e`. Les documents ultérieurs changent le contenu du candidat. Les chemins déclarés par pièce forment une partition contrôlée et les occurrences déclarées sont conservées. Seule la confrontation aux originaux par un tiers habilité établit leur exhaustivité. Les [travaux du cycle 008](../../cycles/008/task-004.md) ne permettent pas de la déduire du catalogue des 2 008 règles activées, des fins enregistrées ou des XML seuls.

## Périmètre

Audit complet unique v9 dans ., branche story/027-evidence. Base explicite, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. Git status, diff local et diff depuis la base concordent sur 20 fichiers modifiés (+2704, −181), sans suppression ni renommage. Au départ 168 fichiers non suivis, dont 157 documents de la story et onze ajouts techniques. Aucun fichier étranger ou généré identifié. SHA-256 des 31 fichiers produit et guides (chemins triés, chacun suivi de NUL et du digest binaire des octets locaux) `0060b0255bfadaccc089b70ee5393797022c9ffbcd528f0cab162470c8981112`. Préfixes contrôlés conformes au reçu 009 pour tools/inspection_inputs.py, tools/inspection_equivalence.py, tools/test_inspection_equivalence.py et docs/guides/workflow.md. Inclure ces trois ajouts tools dans tout export, ainsi que les huit ajouts CI.

- Source, snapshot, client, broker, Jenkins et registre SQLite v4 vers v5 partagent cible et version du pipeline. Six suites CI, ci/README.md et docs/guides/workflow.md. Inclure impérativement ci/promotion.py, review.py, qualification_metrics.py, qualify_probe.py, runner/browser.py, runner/browser.config.cjs, runner/release.test.ts et runner/reporter.cjs. Sans ces ajouts, ci/isolation.py:228 ne pourrait pas lancer le contrôle du paquet.
- ProjectDetail.tsx:95 consomme ProjectEditor.tsx. La modification et web/tests/project-editor.test.tsx concernent le retour du focus après mutation. Contrat PATCH inchangé, aucun exemple HTTP requis.

## Critères et couverture

Les tableaux des cycles antérieurs reprennent les preuves de l’[audit 008](../2026-12-26-0014-97325e7/index.md). Les avis de la présente édition les complètent.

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

Compléments des revues précédentes, sans écriture de test dans cet audit.

- C1 et C2, test_broker.py:2103–2132 simule la requête. Vérifier la décision avec Jenkins authentifié, accord réel et références à jour, puis exiger BLOCKED après déplacement de la cible. Un double ne valide pas l’authentification.
- C3, observer le premier 503 différé indépendamment des deux refus précédents de runner/release.test.ts:97–170. Exiger un seul PATCH, révision intacte et focus conservé ou restauré. Pendant attente, alerte et dialogue, mesurer contraste et débordement à 320 px. En cas de conflit 412 projet, aucun PATCH automatique après GET réussi ou indisponible.
- C4 et C5, comparer SHA, verdicts et largeur sans marqueur sur archives d’échec puis de correction à 80 et 120 colonnes après nettoyage. Les doubles de test_broker.py:1664–1686 ne suffisent pas.
- C6 et C7, sur parent et candidat combiné injecter un signal faible puis retirer une inspection obligatoire dans un essai distinct. Attendre FAIL puis BLOCKED. La couverture du candidat doit être vérifiée avant tout accord.

La revue de couverture v7 confirme les assertions de test_broker.py:843–884,1038–1089,1513 sur conflit, reprise et nettoyage ainsi que le refus anonyme testé dans test_cluster.py:269. Le 412 de web/tests/e2e/ui.test.ts:801–806 concerne le transfert d’une action. Il ne couvre pas le 412 du projet. Les actions restantes relèvent des quatre contrôles existants. Avant revue humaine, automatiser sur copies autorisées les états d’attente et d’erreur à 320 px et le refus d’un inventaire incomplet, notamment quand il manque une occurrence sur deux. Le seuil des 60 000 ms est déjà testé, inutile de répéter le même témoin.

## Exécutions et seuils

Rapports historiques du coordinateur aux cycles 005 et 006, commandes depuis la racine, sur données synthétiques. Python 3.13.7, JDK 25, Gradle 9.9.4, Quarkus 3.40.2, Node 22.20.0, npm 10.9.3 et PostgreSQL 17. Images par empreinte dans le [reçu 005](../../cycles/005/task-005.md). Aucune nouvelle exécution de suite, inspection, Docker, navigateur ou élévation par v9. Les tests de qualification reposent sur des révisions synthétiques successives. Aucun SHA de livraison ni test Jenkins distant. Les six étapes de la sonde incluent tests Java, contrat et packaging, sans détail des compteurs Java dans les reçus de ce cycle. Les sauts ne sont pas ventilés. [Reçu du focus](../../cycles/005/task-005.md) et [reçu de la sonde](../../cycles/005/task-006.md).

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
- Compatibilité. Drainer les travaux avant la mise à niveau coordonnée de six à huit paramètres, l’ancien contrôleur étant refusé (client.py:10–15, jenkins/init.groovy:74 et test_broker.py:1949–1953). Une archive sans manifeste bloque la migration avant modification. Le même SHA sans cible reste dédupliqué en v5. L’archive 026 reste lisible et inéligible, utiliser `retry <id>` pour tester les mêmes entrées avec 027 (test_ci.py:260–314 et test_broker.py:2247–2266). Le JSON status expose trois champs de plus, pipeline, target_ref et target_sha. Aucun consommateur fermé identifié, aucune migration Flyway.

- Robustesse. La transaction immédiate protège migration et réservation (registry.py:73–94,124–154). Une réservation précède le POST. Vérifier en complément la perte d’accusé sous huit admissions simultanées suivie d’une réconciliation unique et une interruption juste après suppression de l’index v4 avec reprise intacte. Le rejeu explicite conserve la cible initiale. La relecture des pointes clôt la décision (promotion.py:143–165).
- Confidentialité et intégrité. Le courtier vérifie tentative, build, dépôt et paramètres Jenkins (broker.py:51–66). Les marqueurs et rapports sont contrôlés par test_build.py:895–920. Un marqueur encodé compléterait la recherche littérale. L’identifiant du navigateur est relu depuis le rapport après vérification de forme (promotion.py:128–130). Vérifier les images immuables approuvées indépendamment de la configuration du candidat (ci/README.md:195–197). Aucun nouveau verrou de dépendance, aucune vérification externe.

- Performance estimée. En migration, une lecture SQL par archive sous verrou d’écriture. En réconciliation, pour J jobs, P tentatives, B builds au total et Q éléments en file, compter 1+J requêtes HTTP, mémoire O(P+B+Q) et jusqu’à O(P×(B+Q)) comparaisons (registry.py:21–32,73–93,172–179 et client.py:78,106–126). Le second passage peut porter le nombre d’étapes de six à douze. Le focus React n’ajoute aucune requête. Mesurer à 100, 1 000 et 10 000 builds simulés les octets reçus, la mémoire et le p95 avant d’envisager une pagination. Attente Jenkins maximale observée de 278,55 s. Superviser les admissions à partir de 60 s, les traces absentes et la saturation. Ces pistes de maintenance n’introduisent aucun seuil supplémentaire.

## Diagnostics statiques

Le [plan](../../cycles/009/plan.json) fixe regressions-v1. Résultats historiques du cycle 005 uniquement. Après 008, les cinq codes de comparaison et les compteurs d’erreurs, avertissements et niveaux faibles sont inconnus. Pour chacun des cinq outils, new, worsened, unchanged, improved et resolved sont inconnus sur le candidat actuel. [Collecte du coordinateur](../../cycles/005/task-004.md) du 25 décembre, 21 h 11 à 21 h 20, sur deux copies privées contrôlées avant et après. Base et HEAD indiqués plus haut. SHA-256 de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` (1630 fichiers), travail local incluant les huit ajouts CI `61414e1304ca21aeb0c5e76d6cf48784a6fa2bd8cd6a8579c32120632d106f8c` (1735 fichiers). Les documents ultérieurs changent l'empreinte globale. Ne pas réattribuer ces mesures au prochain candidat.

Commandes depuis la racine, Python 3.13.7. `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` puis comparaison de chaque paire privée avec le même outil et la même cible, en remplaçant --snapshot par les deux chemins. Codes de comparaison et compteurs erreurs/avertissements/faibles, puis classes new/worsened/unchanged/improved/resolved. Codes individuels des analyseurs et empreintes des configurations inconnus sauf indication. Seuil ESLint zéro (web/package.json:9–13). Avertissements de configuration Gradle non ventilés. Les totaux IntelliJ par gravité ci-dessous résultent du tri exploratoire et ne valent pas classement officiel.

| Outil, version et méthode | Couverture référence et candidat | Compteurs référence puis candidat | Code et classes |
|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 compileJava et compileTestJava | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| TypeScript 5.9.3, tsc --noEmit --listFiles | 39/39 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| ESLint 10.17.0, eslint . au format JSON | 27/27 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| IntelliJ IU-263.9005.84, inspect.bat Project Default sur racines, sorties 0 et 0 | 444/460 puis 467/483 | 20/127/142 puis 32/151/245 classables | 2, ?/?/?/?/? |

Temurin 25 et caches séparés. Contrôles supplémentaires de verifyModules, verifyRunnerStage, Vite et projection de release.test.ts vers web/tests pour typage et lint (codes 0 de la projection). Seize fichiers IDE sans preuve explicite de couverture de chaque côté (8 XML .idea, 6 scripts Kotlin, verrou npm et OutageAuthorizationService.java). Indexation et plugins à attester. GRAMMAR_ERROR 21 puis 20 et STYLE_SUGGESTION 1 puis 1 non classés. Rapprochement exploratoire de 141 ajouts (12 SQL, 25 avertissements, 104 faibles), 287 stables (20 erreurs, 126 avertissements, 141 faibles), deux retraits (un avertissement et un faible), aucune variation de gravité appariée. Vérifier notamment le modèle SQL PostgreSQL face au registre SQLite, les types et variables potentiellement non affectées signalés dans le reçu. Aucune correction déduite avant couverture et revue des gravités. La lecture des gardes par qa_statique ne démontre aucun chemin sans affectation sur les sept signaux. Les ajouts exécutables, tests et commentaires sont repris en revue v9.

`python -B tools/validation_summary.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --full` avec un --reports par paire dans l'ordre du tableau. Quatre paires seules, code 0. Cinq paires, code 2, pending, wait sans jeton, quatre appels, zéro réemploi, une attente. Aucune promotion. Aucune relance de la comparaison. Cet audit examine les preuves nouvelles depuis l’édition de 00 h 14. Suspendre la reprise D01 jusqu'à preuve nouvelle, renouveler les cinq paires après stabilisation.

La [revue automatique 006](../../cycles/006/revue-004.md) confirme neuf activités de découverte et six d’indexation terminées par copie et des listes de plugins concordantes. Seize chemins restent sans preuve par côté. Les niveaux Grazie natifs ne sont pas redéfinis dans le profil. Le contrôle des huit avertissements de typage supplémentaires et des sept affectations ne démontre aucun défaut d’exécution. Deux témoins SQLite 3.50.4 en mémoire passent de v4 à v5 puis v4 sans erreur d’intégrité malgré les douze erreurs supplémentaires du modèle PostgreSQL. Ces éléments ne justifient aucun retrait ni reclassement. Les compteurs exploratoires restent hors tableau des corrections.

## Revue des ajouts et risques résiduels

- SOLID et DRY. La génération du canevas et le classement réutilisent ci/review.py:41–108 et tools/diagnostics.py:139. Les objets restent lisibles par les deux consommateurs, couverts par tools/test_inspection_equivalence.py:121,182–198. Les entrées privées sont isolées de la commande et de la promotion. Le rapprochement des renommages vérifie deux décisions distinctes, ce qui justifie son coût.
- Compatibilité. Un `retry` historique conserve les entrées d’origine. Si une cible est configurée après un essai 026 sans cible, le rejeu sans cible ne peut satisfaire ci/promotion.py:94–97. Pour évaluer la nouvelle cible, demander une admission via `scan` (ci/registry.py:124–162). Vérifier que les deux lignes conservent leurs identités. Ce complément remplace toute lecture ambiguë du conseil historique de rejeu.
- Reprise. Une écriture interrompue de decision.json peut laisser un brouillon inutilisable (tools/inspection_equivalence.py:98–109). Préserver le fichier incomplet hors du dossier avant de préparer une nouvelle décision. Une publication atomique sans écrasement serait une amélioration facultative. Pour les archives Jenkins, interrompre après écriture du paquet avant remplacement du manifeste, puis redémarrer deux fois. Exiger BLOCKED et la conservation des preuves d’origine.
- Confidentialité. Les contrôles de deux réseaux internes, sans port publié ni montage hôte (ci/qualification_metrics.py:47–84), demandent une mesure réelle des accès croisés et des marqueurs dans les journaux. La vérification du condensat ne dispense jamais du contrôle indépendant des droits ni du canal de transmission.

### Combinaison synthétique et équivalence

La tâche 008 prépare des exports à partir de la racine Git courante (tools/inspection_equivalence.py:87–100). Pour une cible strictement ancêtre sans fusion, --combined est utilisable sur un candidat propre. En divergence, ci/snapshot.py:139–151,171–189 crée dans un dépôt temporaire un commit à deux parents. Si la source est déjà contenue dans la cible, le SHA testé est la cible. Dans ces deux cas, tools/diagnostics.py:57–64 exclut la combinaison de son mode linéaire. Ce refus est attendu. Préserver la protection et ne jamais remplacer le SHA de la tentative par celui d’une copie linéarisée.

Pour B04, partir du canevas privé de la tentative via `python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt` (ci/evidence.py:690, ci/promotion.py:100–146). Comparer automatiquement révisions, empreintes et chemins des deux inventaires aux octets des archives de confiance, puis faire vérifier les exports natifs complets ou leur équivalence indépendante pour ces inventaires exacts. Contrôler sur copie le refus d’un export portant le SHA de la seule source. Un reçu local de D01 ou l’accord sur le seul dossier de décision IDE ne vaut pas revue du paquet. En l’absence de preuves compatibles, conserver BLOCKED.

## Reçu des missions v9

26 décembre 2026 à partir de 00 h 49, révision et fichiers ci-dessus. Missions en contexte vierge, sans délégation secondaire. Deux lecteurs au maximum en parallèle. Identifiants préfixés v9- suivis du rôle sans qa_, suffixe 2 pour les vérifications UI. Fenêtres arrondies en heure locale. Plafond de quatre minutes par spécialité et 22 minutes au total. Modèles individuels et frais inconnus. Git en lecture, PowerShell, recherches locales et Python pour inventaires et contrôles documentaires. Registre vérifié avant les lancements par `python -B tools/workflow.py --missions docs/stories/027/cycles/009/missions.json`, code 0.

| Vague | Missions et fenêtres | Avis |
|---|---|---|
| 1 | perimetre et metier 00 h 49–51 | 20 modifications et onze ajouts techniques. Couverture C1 à C7 partielle. |
| 2 | navigation et accessibilite 00 h 51, moins d’une minute | Vérifier les états intermédiaires, le premier 503 différé, le conflit projet et le passage de A à B. |
| 2 | regression et architecture 00 h 51–53 | Drainer les composants avant migration, distinguer rejeu et nouvelle cible. Conception compatible avec les contrôles historiques. ADR et seuils dupliqués à surveiller. |
| 2 | robustesse et securite 00 h 52–54 | Interruption du brouillon sans fausse approbation. Vérifier les deux réseaux et l’origine indépendante de chaque accord. |
| 2 | performance 00 h 53–54 | N4 observé sur deux lots synthétiques. File maximale 278 550 ms. Hors seuils, surveiller la taille des exports JSON lus en mémoire par tools/inspection_inputs.py:29–35 et la contention SQLite. |
| 3 | couverture 00 h 54–56 | Préparer les contrôles B03 à B05 et vérifier le cas 026 après changement de cible. Le seul parent du témoin de tools/test_inspection_equivalence.py:58–64 ne couvre pas la divergence Jenkins. |
| 4 | statique 00 h 55–57 | D01 bloqué, quatre empreintes conformes à 008. Aucune correspondance Grazie validée. Les 12 erreurs SQL supplémentaires de l’ancien essai ne sont pas classées. |
| 4 | execution et nonfunctional 00 h 57–58 | 41, 67, 17 tests en recouvrement. Sauts et cache non ventilés. ci/test_broker.py:126 conditionne un test au partage Windows. N1 et N2 incomplets, N3 partiel et N4 conforme sur les deux lots synthétiques du cycle 006 uniquement. |
| 4 | navigation2 et accessibilite2 00 h 58–59 | Persistance après resélection et retour du focus observés sur reçus. 16 contrôles complémentaires de contraste incomplets, 412 projet à distinguer du conflit d’action et premier 503 différé à isoler. |
| 6 | trace et governance 00 h 59–01 h 00 | Mêmes quatre causes depuis 007 et 008. Aucune dérive relevée, séparation auteur et relecteur confirmée, une seule reprise a8b après a8. |
| 6 | synthese 01 h 00–01 h 01 | NO GO, blocage externe, quatre contrôles toujours ouverts et aucune nouvelle anomalie bloquante établie. Registre vérifié avant verdict à 01 h 00 min 38, code 0. |

Les vérifications UI ont été confiées à deux nouveaux lecteurs avec les scénarios préparés. Repères WCAG à examiner pour B03, 1.4.3, 1.4.4 et 1.4.10 pour contraste, taille et redistribution, 2.4.3, 2.4.7 et 2.4.11 pour focus et 4.1.3 pour annonces. Le passage de A à B pendant la mutation est un complément proposé. Les suggestions de maintenance n’élargissent pas les seuils.

Sondage linguistique de 4 521 lignes ajoutées de code et tests, fichiers non suivis inclus, sans détection de termes français courants. Le filtre ne certifie pas la langue à lui seul. Aucun fichier produit touché. Les revues se limitent aux reçus et aux sources, sans ouverture des pièces privées, relance des suites, inspections, Docker, navigateur ou élévation. En particulier, validate-ui.ps1 n’a pas été relancé. Aucune vague 5 en audit. Les contrôles administratifs et Git restent distincts des vérifications produit. Git diff --check rend 0 avec deux notifications de conversion future de LF en CRLF pour ci/evidence.py et ci/test_build.py.

Le registre valide les déclarations, sans établir l’isolement effectif ni les dépenses. Les durées individuelles des missions antérieures à v9 ne figurent pas dans les reçus examinés. Les fenêtres de v9 sont communes aux lecteurs d’un même lot et indiquent des durées approximatives. Le coordinateur a communiqué cette limite pour le bilan. L’empreinte des 31 fichiers a été vérifiée entre vagues, sans changement. Le plan du cycle 009 reste figé.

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

Les prérequis du tableau concernent la qualification finale. Le plan du cycle 009 reste figé. Aucun redémarrage de cycle ni nouvelle tentative implicite.

## Ordre des actions

1. **D01 reste suspendu.** Les contrôles de 008 sont terminés. Ne pas répéter les campagnes ni l’étude des mêmes pièces. Reprendre 004 sur données nouvelles, après revue de l’isolement et mandat distinct. Compléter les pièces manquantes avant de demander une décision sur une équivalence. Si la voie native est complète, la conserver.
2. **Automatiser avant la revue fonctionnelle.** Les préparatifs distincts sur copies synthétiques de B03 à B05 figurent dans 003. Sous mandat pour les ressources nécessaires, préparer les états intermédiaires, les inventaires, les refus et les sorties CLI. Après D01, contrôler le paquet exact, la combinaison, les seuils et les pièces de la même tentative.
3. **Vérifier au même build.** Après les automatismes, observer le rendu et les annonces, contrôler les originaux, puis obtenir le condensat de la revue complète par canal distinct. Vérifier la décision authentifiée et les refus dépendant de cet accord, sans déploiement.

Après preuve nouvelle et mandat distinct uniquement, commande documentaire de reprise de D01, `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-26-0100-97325e7/D01.md`. Limiter cette reprise à la vérification des preuves. Ce dossier n’autorise aucune correction de code, exécution de tâche ni boucle.

## Conversion en tâches

Le contrôle initial à 01 h 00 min 54 a rendu 0. Le registre a été vérifié avant le lancement de v9-planification, seul rédacteur des deux prompts en attente. L’audit réemploie les deux tâches existantes, sans création, clôture ni exécution. Le plan du cycle 009 et les tâches terminées 001, 002, 005, 006, 007 et 008 restent intacts. Les mises à jour des prompts changent leurs empreintes. Aucun exemple HTTP requis, contrat inchangé.

| Tâche | Origine | Fiches | Après | Responsable et relecture |
|---|---|---|---|---|
| 004 | Réemploi | D01 | 005, 006, 007 et 008 terminées | fix_outillage et qa_statique |
| 003 | Réemploi | B03 et B04 puis B05 | 002 terminée et 004 | story_realisation et qa_nonfunctional |

Le premier numéro disponible dans le graphe est 004. Sa reprise dépend d’une preuve externe. Le prochain numéro libre pour une création éventuelle est 009. Aucune nouvelle mission automatique.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-26-0100-97325e7/index.md --strict` et `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` ont rendu 0. Ordre 004 puis 003. Les profils et les signatures sont présents. Les commandes de qualification sont vérifiées par lecture, sans exécution.

De 01 h 01 à 01 h 03 environ, v9-planification a actualisé uniquement les tâches 004 et 003. Les 132 liens des sept documents ont une cible locale. Contrôle strict et plan vérifiés par v9 à 01 h 02 min 47, codes 0. Fin de l’audit vers 01 h 03 après environ 14 minutes. Écritures limitées à cette édition de cinq pièces, au registre et aux deux prompts ouverts. Aucun changement de code, test, index Git, branche ou publication.

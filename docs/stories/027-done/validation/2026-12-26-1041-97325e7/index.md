# Story 027, audit complet du cycle 011 du 26 décembre 2026 - NO GO

**Le contraste de Save Project est corrigé sur la reconstruction isolée.** Quatre preuves P0 restent nécessaires. Obtenir d'abord la couverture IDE sur les contenus exacts ou une équivalence exhaustive approuvée. Il reste ensuite à vérifier les parcours sur le paquet, les décisions sur la combinaison et l'accord du même build. Promotion suspendue.

[Story](../../story.md) · [Conception](../../conception.md) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Plan 011](../../cycles/011/plan.json) · [Registre](../../cycles/011/missions.json) · [Édition précédente](../2026-12-26-0125-97325e7/index.md)

## Cible et fraîcheur des preuves

., branche story/027-evidence. Base explicite, ancêtre commun et HEAD 97325e7bd8df14c89da8e64073d6458e58071605. Index Git vide. Git status --short --untracked-files=all, diff local et diff depuis la base montrent 21 fichiers suivis modifiés (+2736, -181), 202 non suivis dont 190 pièces de story. Aucun renommage, suppression ou changement étranger repéré.

Les douze ajouts techniques comprennent ci/promotion.py, review.py, qualification_metrics.py, qualify_probe.py, runner/browser.py, runner/browser.config.cjs, runner/release.test.ts, runner/reporter.cjs, tools/inspection_inputs.py, tools/inspection_equivalence.py, tools/test_inspection_equivalence.py et web/tests/e2e/project-errors.test.ts. Les inclure au gel. Le registre SQLite, le courtier et Jenkins partagent la nouvelle identité de construction. ProjectDetail.tsx:95 consomme ProjectEditor. Aucun changement de contrat REST, client généré, migration Flyway ni exemple HTTP requis.

Les 33 fichiers techniques et guides ont pour empreinte locale 0b429904745e42e06673e6d2566840c4163d1b6e8b7242c0300d6f70c75edbd3. SHA-256 sur les chemins triés suivis chacun de NUL et du condensat binaire SHA-256 des octets du fichier. Ce contrôle exclut le dossier de story et ne qualifie aucun candidat.

## Critères et couverture

Les renvois dans ci/ portent sur les sources locales. Les résultats d’exécution proviennent des reçus. [Reçu du cycle 006](../../cycles/006/task-007.md) · [Préparation du cycle 010](../../cycles/010/task-009.md)

| Critère | Action et résultat obligatoire | Preuve et limite |
|---|---|---|
| C1 | Sur build terminal vert, refuser le rapport d’un autre build et lier la décision au pipeline. | promotion.py:52–66,149–166 et test_broker.py:2092,2118,2149,2185. Revue indépendante B05 absente. |
| C2 | Figer la cible, combiner, tracer parents cible/source et SHA testé, bloquer le conflit. | snapshot.py:151–189 et test_broker.py:831,843,1060. Deux main/2 synthétiques b9ee7bd9 et 61f99f02. En avance rapide source réutilisée et liste de parents vide selon conception. Revalider les références B05. |
| C3 | Sur le paquet isolé, refuser puis réessayer la modification, conserver brouillon et focus, incrémenter une fois. | runner/release.test.ts:97–173 et web/src/components/ProjectEditor.tsx:40–75. Contraste B09 rétabli sur copie, vérification B03 et inspections D01 requises. |
| C4 | Sur manifeste complet, relire critère, commande, résultat, durée, empreinte et versions. Refuser un rapport remplacé. | evidence.py:358–409,530 et test_broker.py:644,1089. Substitutions historiques. Rapprochement final B05. |
| C5 | Après échec et correction, distinguer échec, blocage et exemption motivée sans divulguer le contenu brut. | evidence.py:624–661, review.py:118–124 et test_broker.py:1664–1702. Bilans de deux tentatives temporaires à 80 et 120 colonnes vérifiés. Archives du build B05 manquantes. |
| C6 | Interdire cycle, dépendance interdite, accès direct et inspection manquante. | promotion.py:34–49,69–91 et test_broker.py:2206–2217. Trois refus architecturaux historiques et rejet d’un export d’une autre révision sur double. Couverture IDE incomplète D01 et B04. |
| C7 | Sans hook ni SonarQube, comparer au parent cible, refuser nouvelle alerte faible et aggravation, accepter déplacement exact. | review.py:132–148 et test_broker.py:2219. Témoins partiels B04. Le suivi #059 intervient après intégration. |

## Résultats du cycle 011 et parcours UI

[Reçu 010 du cycle 011](../../cycles/011/task-010.md) · [Mesures](../../cycles/011/mesures.json) · [Suivi](../../cycles/011/suivi.md). Les préfixes SHA-256 locaux du test, de ProjectEditor et du CSS concordent avec le reçu corrigé. Les empreintes de mesures.json renvoient à des pièces privées. Traces ZIP, rapports HTML et JSON bruts non relus directement. Exécutions du coordinateur depuis la copie privée des 1 828 fichiers, Docker 29.9.2, Compose 5.6.1, Java 25, Gradle 9.9.4, PostgreSQL 17 temporaire, Node 22.20.0 et npm 10.9.3.

| Commande ou variante | Code | Observé |
|---|---|---|
| npm.cmd --prefix web ci --offline --no-audit --no-fund puis run check et run lint | 0 chacun | 452 paquets, 12,626 s, typage 2,846 s et lint 4,058 s. Seuil ESLint zéro. |
| npm.cmd --prefix web test puis run build | 0 chacun | 80 tests dans neuf fichiers en 6,32 s, commande 7,230 s, Vite 3,923 s. |
| powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, avant, iac-ui-b28bfdb3bc48 | 1 attendu | Playwright 41,071 s, 41 verts et 3 échecs. 4, 3 et 3 trames sous 4,5. |
| Même commande corrigée, iac-ui-eedf219fdf18 | 0 | 42,936 s, 44/44, 27 trames conformes sur 27. |
| Même commande avec ancien CSS et nouveau TSX, iac-ui-a776b7b5481e | 1 attendu | 43,169 s, 41 verts et 3 échecs. 4, 4 et 4 trames sous 4,5. |

[B09](../2026-12-26-0125-97325e7/B09.md) P2 résolu sur le cas caractérisé. Chromium Playwright 1.66.1, un worker, 44 traces par passage sans saut ni reprise. Aucune violation ni indétermination sur six audits axe-core 4.14.1 par passage hors états de reprise. Nettoyage des piles confirmé au reçu. Avertissement de chargement natif Gradle distinct du comportement UI. Chaque cas comporte neuf observations actives et focalisées. Minimum 1,708118 avant et sur témoin, 5,001743 après correction dès la première trame. Le repère WCAG 2.2 1.4.3 est 4,5 pour 1. La neutralisation de la transition vise uniquement Save Project dans web/src/index.css:64-66 et web/src/components/ProjectEditor.tsx:116. Les couleurs calculées ne mesurent pas la cadence physique.

**Projet Atlas, Chromium sans interface à 320 × 800, clavier, API interceptée.** web/tests/e2e/project-errors.test.ts:28–139 part d’un chargement neuf, sélectionne Atlas, modifie le nom et la description puis retient le premier PATCH, If-Match de révision 7. Les contrôles sont verrouillés pendant l’attente. Après 503 ou 412 suivi d’un GET 200 ou 503, l’alerte et le brouillon sont présents, le bouton actif a le focus, son centre est atteignable et le formulaire ne déborde pas horizontalement. Tab puis annulation et réouverture rendent les données actualisées ou en cache. Un seul PATCH. Vérifié sur double. Aucun stockage réel ni second PATCH de reprise dans ces tests.

**Contrôle indéterminé B03.** Au cycle 010, six observations axe-core 4.14.1 sur #edit-description. Bordures comprises, le rectangle de 240 × 40 dépasse la hauteur de défilement 38. Le diagnostic de fullyEncompasses et les 9 044 points intérieurs par cas qui renvoient le champ expliquent le signal elmPartiallyObscured sur cette copie. Ne pas le reclasser ni le cumuler avec les seize analyses historiques. Vérifier la lisibilité réelle.

Le profil ci/runner/browser.config.cjs:5 sélectionne accessibility, workflow, ui et release. Il exclut project-errors et gateway. Vérifier séparément les trois refus sur le paquet exact sans modifier les seuils. Refaire au pointeur et au clavier, examiner Maj+Tab, zoom natif à 200 %, annonces, cibles sans survol et focus après déplacement volontaire. Lors du changement de A vers B pendant le PATCH de A, contrôler l’annulation du changement puis sa confirmation et l’absence de transfert de brouillon, de message ou de focus vers B. Vérifier la persistance après actualisation et resélection. Ces contrôles restent bloqués sur le paquet. Aucune certification WCAG.

### Reçus du cycle 010, antérieurs au changement CSS

Selon les reçus du coordinateur, Python 3.13.7 depuis la racine, Node 22.20.0 et npm 10.9.3 sur copie privée de web. Aucune exécution produit par v10. Les preuves synthétiques sont distinctes de la [qualification suspendue](../../cycles/010/task-003.md).

| Commande ou observation | Code | Résultat et portée |
|---|---|---|
| python -B -m unittest ci.test_broker.PromotionTests ci.test_broker.AdmissionTests.test_sanitized_failure_and_corrected_build_remain_readable | 0 | 8 succès en 11,180 s. Jenkins simulé. CLI dans le processus après retrait du dépôt, codes 1 et 0, SHA, URL, verdict, largeur et marqueur. L’export IDE avec SHA source et digest recalculé est lu puis rejeté par le comparateur et la décision BLOCKED. |
| npm.cmd ci --offline --no-audit --no-fund puis npm.cmd run check, run lint et run build | 0 | 452 paquets. Typage, lint au seuil zéro et Vite sur copie. Pas de nouvelle comparaison par paire. |
| node node_modules/@playwright/test/cli.js test --config=run010.cjs project-errors.test.ts --workers=1 --retries=0 | 0 | Trois succès sans saut ni reprise, Chromium Playwright 1.66.1, 3,281 s. Avertissement de couleurs du terminal. Trois traces privées et empreinte de run010.json au reçu. |
| Même série après save.blur() sur variante privée | 1 attendu | Trois échecs de toBeFocused en 6,160 s. |
| Sondes privées confirm, geom, frames, control et implicit | 0 | Trois parcours par variante en 5,5 / 4,0 / 3,1 / 3,2 / 3,1 s. Les codes attestent la collecte. Voir [mesures et empreintes](../../cycles/010/contraste.md). |

## Historique des exécutions et seuils N1 à N4

Rapports historiques du coordinateur aux cycles 005 et 006, commandes depuis la racine, sur données synthétiques. Python 3.13.7, JDK 25, Gradle 9.9.4, Quarkus 3.40.2, Node 22.20.0, npm 10.9.3 et PostgreSQL 17. Images par empreinte dans le [reçu 005](../../cycles/005/task-005.md). Aucune nouvelle exécution de suite, inspection, Docker, navigateur ou élévation par v11. Les tests de qualification reposent sur des révisions synthétiques successives. Aucun SHA de livraison ni test Jenkins distant. Les six étapes de la sonde incluent tests Java, contrat et packaging, sans détail des compteurs Java dans les reçus de ce cycle. Les sauts ne sont pas ventilés. [Reçu du focus](../../cycles/005/task-005.md) et [reçu de la sonde](../../cycles/005/task-006.md).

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

### Parcours UI historiques des cycles 005 et 006

Sur reçus des cycles 005 puis 006, Chromium isolé, Playwright 1.66.1, axe et adaptateur 4.14.1. Clavier et pointeur à 1280 × 800, 390 × 800, 320 × 800 et 640 × 400 pixels CSS avec facteur 2 pour le dernier. Aucune nouvelle session graphique, aucun DOM brut, results.json ou html/index.html général relu par les agents. Les reçus ne remplacent pas une vérification humaine. La pile validate-ui.ps1 reconstruit localement et son injection CDI diffère du refus simulé via le navigateur sur le paquet Jenkins. Aucune certification WCAG.

| Écran, état et saisie | Étapes et attendu | Résultat et preuve |
|---|---|---|
| Projet A, clavier et pointeur | Sélectionner, modifier, annuler puis rouvrir. Sur description vide puis remplie, déclencher un PATCH 503 immédiat puis retenu 300 ms. Conserver saisie, révision, alerte et focus visible sur Save Project, respecter le déplacement volontaire vers Action Title. | Vérifié sur paquets synthétiques, refus réseau simulé. runner/release.test.ts:65–173 contrôle commande active et rectangle avant toute nouvelle tabulation. [Contre-épreuve](../../cycles/005/task-005.md) sur d712a91b, ordre des descriptions inversé, 16/16 retours après refus. |
| Projet A, nouvelle tentative, double clic au pointeur | Un seul PATCH de reprise, une révision, Project saved. et focus Edit Project. | Vérifié sur les lots sains, 16/16 retours après succès sur la contre-épreuve. Le témoin edit après annulation peut refléter une ouverture antérieure. Le contrôle direct du focus et du rectangle reste indépendant. |
| Action, conflit et liaison, clavier et pointeur | Conserver le brouillon, confirmer le remplacement, vérifier son absence dans B avant liaison puis sa présence, actualiser et resélectionner A. | Suites vertes agrégées, release.test.ts:175–230 et web/tests/e2e/workflow.test.ts:417–435. Persistance sur stockage jetable après resélection, restauration automatique non démontrée. Listes vides simulées distinctes des données persistées. |
| Projet A, formulaire en erreur | Vérifier contraste, visibilité sans masquage, Tab et Maj+Tab, annonces, accès sans survol et zoom natif à 200 %. | B03 bloqué. Les audits release à l'issue du parcours ne couvrent pas cet état. 16 analyses complémentaires de color-contrast incomplètes sur #edit-description, emptyValue ou elmPartiallyObscured. Aucune violation confirmée lors de ces essais anciens. Zéro analyse incomplète dans les bilans normaux du cycle 006 ne tranche pas ce point. Examiner la description renseignée et le rendu réel avec lecteur d'écran. |

La [procédure](../../cycles/003/validation-manuelle.md) donne accès aux archives pendant au plus 30 minutes. Prévoir après les automatismes une session graphique isolée servant le même paquet. Les installations des essais sont fermées. Le 412 projet simulé dans web/tests/components.test.tsx:319–336 et le conflit d'action réel ne vérifient pas ensemble les effets d'une mise à jour concurrente du projet dans le navigateur. En complément, vérifier sur description renseignée le 412 projet, GET réussi ou indisponible, alerte, Tab puis retour, annulation et réouverture.

## Conception, compatibilité et risques

- SRP et DIP. Le courtier vérifie tentative, dépôt, build et paramètres (ci/broker.py:45–66). La décision réunit les preuves et délègue le classement à review.py et tools/diagnostics.py (ci/promotion.py:100–165). OCP et ISP. Les outils IDE réutilisent des fonctions de normalisation et classement ciblées (tools/inspection_equivalence.py:54–69). LSP sans nouvelle hiérarchie. KISS et YAGNI. Le retour du focus reste local à React sans nouvelle requête. DRY. L’ordre des six étapes est répété dans ci/jenkins/Jenkinsfile:22–25 et le seuil des quatre contrôles de passerelle dans ci/isolation.py:213 et ci/promotion.py:82. Conserver les tests indépendants si ces règles évoluent.
- Compatibilité. Drainer les requêtes 026 avant bascule du contrôleur et du courtier. Une archive sans manifeste bloque la migration SQLite v4 vers v5 avant écriture (ci/registry.py:13–35,73–94). Vérifier lecture v1/v2 après récupération. L’admission déduplique désormais aussi par cible. Le rejeu explicite conserve la cible historique. Une cible déplacée demande une nouvelle admission. Harmoniser l’ADR 002 avec le [complément de conception](../../conception.md) lors de la revue documentaire.
- Robustesse. Tester deux admissions simultanées suivies d’une perte de réponse Jenkins. Attendre une seule ligne unknown, sans resoumission automatique (ci/registry.py:124–178). Sur réponse PATCH perdue, vérifier une seule modification persistante avec la même clé à commande identique. Un brouillon decision.json tronqué après interruption reste à préserver hors du répertoire avant reprise (tools/inspection_equivalence.py:99–109).
- Sécurité. Le lecteur recoupe les empreintes et les pointes avant décision. L’image du navigateur est reprise du rapport (ci/promotion.py:128–130). Vérifier sa provenance et celle du runner indépendamment du candidat, les droits sur les archives et l’accord reçu par canal distinct. Contrôler marqueurs, séparation des réseaux et accès croisés réels dans B05. Aucun verrou de dépendance modifié.
- Performance estimée. Pour P tentatives, J jobs, B builds et Q entrées en file, ci/client.py:106–126 implique 1+J appels, mémoire O(P+B+Q) et jusqu’à P×(B+Q) comparaisons. Surveiller file, saturation, contention SQLite, durée de collecte et taille des exports IDE entièrement lus en mémoire.
- N4, point de lecture à conserver dans B05. Après 40 s de détection et 30 s supplémentaires, ci/qualification_metrics.py:253–258 affiche 40 000, 70 000 et 30 000 ms pour detectionMs, admissionMs et detectionToAdmissionMs. La sonde de concurrence exige également une admission sous 60 s depuis le départ (ci/test_build.py:999–1010). Elle peut donc s’arrêter avant le bilan. ci/qualify_probe.py:248 nomme admissionMs le seul second intervalle. Les gardes de ci/review.py:129 et ci/promotion.py:132 s’appliquent séparément et n’échoueraient pas sur ces deux durées seules. Distinguer les origines dans les relevés. Aucun dépassement observé. Ce cas théorique ne modifie pas le seuil de détection de la story et ne démontre aucun accord indu.

## Diagnostics statiques

Le [plan](../../cycles/011/plan.json) fixe regressions-v1. Résultats historiques du cycle 005 uniquement. Après 010, les cinq codes de comparaison et les compteurs d’erreurs, avertissements et niveaux faibles sont inconnus. Pour chacun des cinq outils, new, worsened, unchanged, improved et resolved sont inconnus sur le candidat actuel. [Collecte du coordinateur](../../cycles/005/task-004.md) du 25 décembre, 21 h 11 à 21 h 20, sur deux copies privées contrôlées avant et après. Base et HEAD indiqués plus haut. SHA-256 de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` (1630 fichiers), travail local incluant les huit ajouts CI `61414e1304ca21aeb0c5e76d6cf48784a6fa2bd8cd6a8579c32120632d106f8c` (1735 fichiers). Les documents ultérieurs changent l'empreinte globale. Ne pas réattribuer ces mesures au prochain candidat.

Commandes depuis la racine, Python 3.13.7. `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` puis comparaison de chaque paire privée avec le même outil et la même cible, en remplaçant --snapshot par les deux chemins. Codes de comparaison et compteurs erreurs/avertissements/faibles, puis classes new/worsened/unchanged/improved/resolved. Codes individuels des analyseurs et empreintes des configurations inconnus sauf indication. Seuil ESLint zéro (web/package.json:9–13). Avertissements de configuration Gradle non ventilés. Les totaux IntelliJ par gravité ci-dessous résultent du tri exploratoire et ne valent pas classement officiel.

| Outil, version et méthode | Couverture référence et candidat | Compteurs référence puis candidat | Code et classes |
|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 compileJava et compileTestJava | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| TypeScript 5.9.3, tsc --noEmit --listFiles | 39/39 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| ESLint 10.17.0, eslint . au format JSON | 27/27 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| IntelliJ IU-263.9005.84, inspect.bat Project Default sur racines, sorties 0 et 0 | 444/460 puis 467/483 | 20/127/142 puis 32/151/245 classables | 2, ?/?/?/?/? |

Temurin 25 et caches séparés. Contrôles supplémentaires de verifyModules, verifyRunnerStage, Vite et projection de release.test.ts vers web/tests pour typage et lint (codes 0 de la projection). Seize fichiers IDE sans preuve explicite de couverture de chaque côté (8 XML .idea, 6 scripts Kotlin, verrou npm et OutageAuthorizationService.java). Indexation et plugins à attester. GRAMMAR_ERROR 21 puis 20 et STYLE_SUGGESTION 1 puis 1 non classés. Rapprochement exploratoire de 141 ajouts (12 SQL, 25 avertissements, 104 faibles), 287 stables (20 erreurs, 126 avertissements, 141 faibles), deux retraits (un avertissement et un faible), aucune variation de gravité appariée. Vérifier notamment le modèle SQL PostgreSQL face au registre SQLite, les types et variables potentiellement non affectées signalés dans le reçu. Aucune correction déduite avant couverture et revue des gravités. La lecture historique des gardes par qa_statique ne démontre aucun chemin sans affectation sur les sept signaux. Les ajouts exécutables, tests et commentaires sont repris en revue v11.

`python -B tools/validation_summary.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --full` avec un --reports par paire dans l'ordre du tableau. Quatre paires seules, code 0. Cinq paires, code 2, pending, wait sans jeton, quatre appels, zéro réemploi, une attente. Aucune promotion. Aucune relance de la comparaison. Cet audit examine les preuves nouvelles depuis l’édition de 01 h 00. Suspendre la reprise D01 jusqu'à preuve nouvelle, renouveler les cinq paires après stabilisation.

La [revue automatique 006](../../cycles/006/revue-004.md) confirme neuf activités de découverte et six d’indexation terminées par copie et des listes de plugins concordantes. Seize chemins restent sans preuve par côté. Les niveaux Grazie natifs ne sont pas redéfinis dans le profil. Le contrôle des huit avertissements de typage supplémentaires et des sept affectations ne démontre aucun défaut d’exécution. Deux témoins SQLite 3.50.4 en mémoire passent de v4 à v5 puis v4 sans erreur d’intégrité malgré les douze erreurs supplémentaires du modèle PostgreSQL. Ces éléments ne justifient aucun retrait ni reclassement. Les compteurs exploratoires restent hors tableau des corrections.

## Avis complémentaires du cycle 011

Les 81 rapports de contraste recalculés à partir des couleurs sRGB de mesures.json concordent à 1e-10 près. Sur le paquet, vérifier l'ordre Atlas → Project Name → Edit Project → Name → Project description → Project status → Save Project puis Cancel Project Edit et retour. Examiner les traces intermédiaires car tabTo permet un tour complet. Après un 412, Save Project conserve l'ancienne révision jusqu'à annulation et réouverture. Contrôler la visibilité du message et la récupération de la saisie avant cette opération. Confirmer l'identité de B, l'absence de l'action privée de A puis la liaison. L'action partagée seule ne suffit pas.

Les adaptations SQLite et Jenkins imposent de drainer les demandes 026 avant bascule coordonnée (ci/README.md:156). Utiliser un rejeu explicite pour une admission identique sans cible. Les variantes source seule et combinaison restent contrôlées dans ci/test_broker.py:2206-2268. Aucun changement de REST ni de verrou. Contrôler dans la qualification les refus inter-tentatives, le filtrage des journaux, les images de confiance et les marqueurs. Les contrôles de code seuls ne démontrent pas les droits de l'installation.

Pistes facultatives, sans nouvelle exigence. Vérifier la réponse perdue après écriture d'un PATCH suivie du rejeu de la même commande et de la même clé, avec un seul effet persistant. Vérifier la réservation unique sur huit admissions avec réponse Jenkins perdue et réconciliation après redémarrage. Pour la maintenabilité de ci/runner/browser.py:13-72,119-140, envisager de dériver les effectifs de la liste de titres de confiance pour éviter un oubli lors d'une extension. Maintenir la comparaison indépendante avec le rapport.

Côté performance, un rapprochement ajoute une lecture SQLite, jusqu'à P mises à jour et les appels Jenkins décrits plus haut (ci/registry.py:165-179, ci/client.py:106-134). Le délai par appel ne borne pas le total. Observer les états unknown persistants et le volume des historiques. Git limite les objets à 64 Mio par lecture, le paquet à 128 Mio et la revue à 4 Mio. Mesurer aussi la mémoire lors de la lecture intégrale des exports et traces.

## Reçu v11 et avis indépendants

Le 26 décembre, début à 10 h 26, mandat maximal de 22 minutes. Identifiants v11- suivis du rôle sans qa_, suffixe 2 pour les vérifications UI. Chaque lecteur dispose de quatre minutes au maximum dans un contexte neuf, deux au plus simultanément. Intervalles approximatifs en heure locale. Modèles individuels et frais inconnus. Git en lecture, PowerShell, Python et recherches locales pour documents, inventaires et contrôle du registre. Seul v11 a modifié le registre pour la validation. Aucune commande produit ni nouvelle inspection, Docker, navigateur, élévation ou ressource externe par v11 ou ses lecteurs. Les profils et déclarations ont été contrôlés par python -B tools/workflow.py --missions docs/stories/027/cycles/011/missions.json avant les attributions. Les avis de vague 4 examinent les reçus du coordinateur. Aucune relance du contrôle en attente.

| Vague | Missions et fenêtres | Avis |
|---|---|---|
| 1 | perimetre et metier, 10 h 27-29 | 33 fichiers techniques et guides, C1-C7 partiels. |
| 2 | navigation et accessibilite, 10 h 29-31 | Contrôler identité de B, reprise 412, ordre réel, masquage et annonces. |
| 2 | regression et architecture, 10 h 30-32 | Drainage 026, risque de divergence entre inventaires, aucune rupture REST démontrée. |
| 2 | robustesse et securite, 10 h 32-33 | Perte de réponse, vérifications des droits et de l'isolement. |
| 2 | performance, 10 h 33-34 | N4 historique et coût du rapprochement. |
| 3 | couverture, 10 h 34-35 | Matrice C1-C7 ci-dessus. Cas Windows conditionnel ci/test_broker.py:126. Aucune dépendance d'ordre entre tests relevée. Les étapes de mutation d'un même scénario peuvent masquer les étapes suivantes en cas d'échec. |
| 4 | statique, 10 h 35-36 | Aucune comparaison fraîche. Le contrôle TypeScript et ESLint sur copie ne lève pas D01. |
| 4 | execution et nonfunctional, 10 h 36-38 | N1 et N2 partiels, N3 sur copie, N4 historique uniquement. Cache et sauts Java inconnus. La couverture 446/462 concerne les combinaisons 004, les valeurs 444/460 et 467/483 concernent la collecte locale 005. |
| 4 | navigation2 et accessibilite2, 10 h 38-39 | B09 résolu sur copie. À 390 × 844, web/tests/e2e/workflow.test.ts:284-340 vérifie déjà identité et isolation, sans PATCH retenu. La reprise reste à contrôler sur paquet. |
| 5 | Sans objet | Audit sans corrections. |
| 6 | trace et governance, 10 h 39-40 | Les quatre causes P0 persistent depuis les cycles 009 et 010. Empreintes des trois fichiers conformes. Séparation a10, i10 et r10 vérifiée. Aucun dépassement observé. Le registre ne prouve ni isolation effective ni coûts ou horaires individuels. |
| 6 | synthese, 10 h 40-41 | NO GO confirmé. Quatre contrôles P0 et blocage externe. Aucune nouvelle rupture démontrée. |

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
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | Aucun | Justifier la couverture IDE puis renouveler les cinq comparaisons |
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Vérifier les parcours sur le paquet exact |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Vérifier la décision sur la combinaison réelle |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md) | Authentifier la décision du même build |

La [suspension D01](../../cycles/011/task-004.md) persiste indépendamment de la résolution de B09. La tâche 008 fournit le moyen de vérifier une équivalence, sans accord indépendant. Le [brouillon historique](../../cycles/009/task-008.md) de 00 h 47 comptait 444 puis 482 chemins sans pièce et seize compléments incomplets par côté. Son refus sans approbation était attendu.

Après preuve nouvelle, revue des habilitations et de l'isolement et mandat distinct uniquement, commande de reprise de D01, `$validation-workflow-fr story 027 UI base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-26-1041-97325e7/D01.md`. Aucune tâche lancée ici. Achever les automatismes sur la combinaison avant la revue humaine du rendu et des annonces, puis confronter les originaux du même build et le condensat approuvé transmis indépendamment.

## Planification et vérification documentaire

Le contrôle initial de 10 h 41 rend 0. Le prochain numéro disponible reste 011. Aucun nouveau prompt ni exemple HTTP à créer, les contrats REST restent inchangés. v11-planification a actualisé uniquement les tâches ouvertes. Le plan du cycle 011 conserve les empreintes antérieures. Le SHA-256 du prompt terminé 010 concorde avec le plan. La résolution locale de B09 précède la conversion.

| Tâche | Priorité et fiches | Prérequis | Attribution |
|---|---|---|---|
| 004 | Réemploi P0, D01 | 005, 006, 007, 008 et 010 terminées | fix_outillage et qa_statique |
| 003 | Réemploi P0, B03 et B04 puis B05 | 002 et 009 terminées, 004 ouverte | story_realisation et qa_nonfunctional |

Seule 004 est en tête du graphe. Elle reste suspendue à la preuve indépendante. Aucune exécution, clôture ou relance de cycle dans cette passe. Les vérifications documentaires ne changent pas le verdict produit.

Commandes depuis la racine, code 0 chacune après actualisation.

- `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-26-1041-97325e7/index.md --strict`
- `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027`
- `python -B tools/workflow.py --missions docs/stories/027/cycles/011/missions.json`

Vérification des profils, des signatures, des liens et du contenu par lecture. Contrôle linguistique des ajouts de code, commentaires et tests par sondage et recherche de termes français courants dans les 9 847 lignes hors Markdown des fichiers techniques, sans écart relevé. Ce sondage ne certifie pas la langue à lui seul. Aucun fichier produit modifié par v11. Empreinte des 33 fichiers inchangée. Git diff --check sans écart, notifications préexistantes de conversion future LF vers CRLF dans ci/evidence.py et ci/test_build.py. Même branche et même révision, index Git vide. De 223 à 228 chemins au statut, cinq pièces supplémentaires pour cette édition. Le registre et les deux prompts figuraient déjà dans les fichiers non suivis.

v11-planification de 10 h 41 à 10 h 43. Encodage UTF-8 vérifié après rectification des accents dans les prompts. 160 renvois locaux vérifiés dans les cinq pièces et les deux prompts. Fin de v11 vers 10 h 43 après environ 17 minutes.

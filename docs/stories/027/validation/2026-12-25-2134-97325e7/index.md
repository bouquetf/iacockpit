# Story 027 — Audit du 25 décembre 2026 — NO GO

[Story](../../story.md) · [Conception](../../conception.md) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Plan 005 figé](../../cycles/005/plan.json) · [Registre](../../cycles/005/missions.json) · [Édition précédente](../2026-12-25-1552-97325e7/index.md)

La comparaison IntelliJ reste incomplète. Les paquets synthétiques montrent le rétablissement du focus après refus et le maintien des trois bilans en cas d'échec. La décision sur les cinq comparaisons du candidat combiné et l'attestation indépendante du même build restent à établir. Aucune promotion.

## Périmètre et état local

Audit v5 unique, story entière dans ., branche story/027-evidence. Base, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. Git status, diff local et diff depuis la base concordent sur 20 modifications suivies (+2629, -181), sans suppression ni renommage, plus 99 pièces de story et huit ajouts CI non suivis au départ. Aucun travail étranger ni code généré identifié. SHA-256 des 28 fichiers produit et guide, chemins triés suivis de NUL et du digest binaire des octets locaux de chaque fichier, `91ec5894a840f77f8d0100ceb96b84571977528fa420cb2f2796053cd7633718`. Cet inventaire diffère de l'empreinte globale des diagnostics et des dépôts de test.

- Source, snapshot, client, broker, Jenkins et registre SQLite v4 vers v5 partagent la cible et la version du pipeline. Vérifications du paquet dans ci/isolation.py:213-235, runner/probe.py, jenkins/Jenkinsfile:59-75 et evidence.py. Six suites CI, ci/README.md et docs/guides/workflow.md. Inclure impérativement ci/promotion.py, review.py, qualification_metrics.py, qualify_probe.py, runner/browser.py, runner/browser.config.cjs, runner/release.test.ts et runner/reporter.cjs. Sans les ajouts CI, le module browser importé par isolation.py:12 manquerait.
- ProjectDetail.tsx:95 consomme ProjectEditor.tsx. La modification et web/tests/project-editor.test.tsx concernent le retour du focus après mutation. Contrat PATCH inchangé, aucun exemple HTTP requis.

## Matrice des critères et des risques

Chemins relatifs à ci/ sauf indication contraire. Les tests cités renseignent la couverture prévue. Les comptes rendus [005](../../cycles/005/task-005.md), [006](../../cycles/005/task-006.md) et [suivi](../../cycles/005/suivi.md) donnent des résultats par suite. Ils ne présentent pas une trace nominative de chaque test Python.

| Critère | Action et résultat obligatoire | Preuve et limite |
|---|---|---|
| C1 | Sur build terminal vert, refuser le rapport d'un autre build et lier la décision au pipeline. | promotion.py:52–66,149–166 et test_broker.py:1596,2030. Reçus et refus documentés, décision réelle B05 en attente. |
| C2 | Figer la cible, combiner, tracer parents cible/source et SHA testé, bloquer le conflit. | snapshot.py:151–189 et test_broker.py:784,796,1013. Deux builds sur dafc90e1 avec parents 8a880227 et c59585b8. Avance rapide avec source réutilisée et liste de parents vide selon conception. |
| C3 | Sur le paquet isolé, refuser puis réessayer la modification, conserver brouillon et focus, incrémenter une fois. | runner/release.test.ts:97–173, web/src/components/ProjectEditor.tsx:40–75 et web/tests/project-editor.test.tsx:48. Preuve synthétique B07, vérification B03 et inspections D01 requises. |
| C4 | Sur manifeste complet, relire critère, commande, résultat, durée, empreinte et versions. Refuser un rapport remplacé. | evidence.py:358–409 et test_broker.py:1042,1809. Substitutions historiques, nouvelle collecte B08 vérifiée. Rapprochement final B05. |
| C5 | Après échec et correction, distinguer échec, blocage et exemption motivée sans divulguer le contenu brut. | evidence.py:624–661, review.py:118–124 et test_broker.py:556,1617,2157. Traces expurgées et consultation partielle. Relecture exhaustive à 80 et 120 colonnes B05. |
| C6 | Interdire cycle, dépendance interdite, accès direct et inspection manquante. | promotion.py:34–49,69–91 et test_broker.py:2087,2123. Trois refus architecturaux historiques. Couverture IDE incomplète D01 et B04. |
| C7 | Sans hook ni SonarQube, comparer au parent cible, refuser nouvelle alerte faible et aggravation, accepter déplacement exact. | review.py:132–148 et test_broker.py:2144–2186. Témoins partiels B04. Le suivi #059 intervient après intégration. |

## Exécutions et seuils

Rapports du coordinateur, commandes depuis la racine, sur données synthétiques. Python 3.13.7, JDK 25, Gradle 9.9.4, Quarkus 3.40.2, Node 22.20.0, npm 10.9.3 et PostgreSQL 17. Images par empreinte dans le [reçu 005](../../cycles/005/task-005.md). Aucune nouvelle exécution de suite, inspection, Docker, navigateur ou élévation par v5. Les tests de qualification reposent sur des révisions synthétiques successives. Aucun SHA de livraison ni test Jenkins distant. Les six étapes de la sonde incluent tests Java, contrat et packaging, sans détail des compteurs Java dans les reçus de ce cycle. Les sauts ne sont pas ventilés.

| Contrôle | Code | Observations |
|---|---|---|
| Copie isolée npm.cmd --prefix web ci --offline --no-audit --no-fund, puis tests ciblés project-editor | Installation réussie, test 1 puis 0 | 452 paquets. Annulation, refus implicite et déplacement externe en échec avant correction, puis 11/11 verts sans avertissement act. |
| npm.cmd --prefix web test, run check et run lint | 0 | 80 tests dans neuf fichiers en 5,86 s, typage et lint verts. |
| python -B -m unittest ci.test_runner | 0 | Neuf tests, 1,306 s. Recouvrement avec le complément ci-dessous. |
| python -B -m ci.qualify_probe 04899cdbe76bc9979e92899de53a6d00fba1737f --copies 2 puis option --concurrency | 0 et 0 | Deux copies et trois tentatives en concurrence. Dernier témoin submit B07, avant la reprise de la sonde B08. |
| python -B -m unittest ci.test_build ci.test_broker | 0 | 90 tests en 2543,853 s. Pièces, interruption, délai, saturation et refus. |
| python -B -m unittest ci.test_ci ci.test_runner ci.test_python_checks ci.test_cluster | 0 | 52 tests en 240,221 s. Nombre de sauts inconnu. |
| python -B -m ci.qualify_probe ae27119b5a199db60007cee58d27a8a63dfbbeb8 --concurrency | 0, 0, 1 et 1 | Deux piles saines, puis deux injections contrôlées d'un message différent à 320 px. Trois bilans par lot, dont deux PASS et un REJECTED pour chaque injection, échec en premier puis dernier. Cas 7 et 8 et empreintes des traces disponibles. |

| Seuil requis | Observations et décision |
|---|---|
| N1, C1–C5 | [Substitutions](../../cycles/004/focus.md) de 46 champs et 12 rapports, [échange](../../cycles/004/complement.md) de paquets et rapports verts sans recalcul des empreintes refusés. Cycle 005, séparation échantillonnée runner, application et navigateur, témoins persistés séparément. Inventaire final vide et aucun marqueur divulgué signalé. Relecture exhaustive après nettoyage à 80 et 120 colonnes et revue authentifiée manquantes. |
| N2, C6–C7 | [Trois refus architecturaux](../../cycles/003/qualification.md) sur quatre attendus au total. [Combinaisons 004](../../cycles/004/combinaisons.md), signal faible sur weak, déplacement stable et aggravation sur profil témoin. 446/462 chemins IDE par projet et trois BLOCKED sans revue. Décision non démontrée. |
| N3, C3 | Les cinq exécutions saines de 005 puis les six paquets sains de 006 passent les parcours. 47 cas et 14 contrôles axe par paquet sur les six derniers. Voir limites UI. |
| N4, C1–C2 | Trois demandes sur deux branches avec reprise. Sur douze tentatives, détection 51–154 ms sous 60 s, admission 63–188 ms, collecte exploratoire 68–109 ms, phases cumulées 221942–356349 ms et Jenkins 255060–413547 ms sous 1800000 ms. Lots sains à un agent par branche et deux au total. Marqueur de fin absent en échec, intervalles incomplets pour les injections. |

Deux piles froides consécutives, pas de garantie de purge du cache hôte. Quotas par runner de 4 CPU, 8 Gio et 10 Gio temporaires. Maximum observé 2839891968 octets et 863168 Kio temporaires. Pas maximal observé 3,63 s. Ne pas exclure des pics entre lectures. Surveiller les files, la durée de collecte et la saturation jusqu'à la fin des essais. [Mesures individuelles](../../cycles/005/task-006.md).

## Parcours UI

Sur reçus, Chromium isolé, Playwright 1.66.1, axe et adaptateur 4.14.1. Clavier et pointeur à 1280 × 800, 390 × 800, 320 × 800 et 640 × 400 pixels CSS avec facteur 2 pour le dernier. Aucune nouvelle session graphique, aucun DOM brut, results.json ou html/index.html général relu par les agents. Les reçus ne remplacent pas une vérification humaine. La pile validate-ui.ps1 reconstruit localement et son injection CDI diffère du refus simulé via le navigateur sur le paquet Jenkins. Aucune certification WCAG.

| Écran, état et saisie | Étapes et attendu | Résultat et preuve |
|---|---|---|
| Projet A, clavier et pointeur | Sélectionner, modifier, annuler puis rouvrir. Sur description vide puis remplie, déclencher un PATCH 503 immédiat puis retenu 300 ms. Conserver saisie, révision, alerte et focus visible sur Save Project, respecter le déplacement volontaire vers Action Title. | Vérifié sur paquets synthétiques. runner/release.test.ts:65–173 contrôle commande active et rectangle avant toute nouvelle tabulation. [Contre-épreuve](../../cycles/005/task-005.md) sur d712a91b, ordre des descriptions inversé, 16/16 retours après refus. |
| Projet A, nouvelle tentative, double clic au pointeur | Un seul PATCH de reprise, une révision, Project saved. et focus Edit Project. | Vérifié sur les lots sains, 16/16 retours après succès sur la contre-épreuve. Le témoin edit après annulation peut refléter une ouverture antérieure. Le contrôle direct du focus et du rectangle reste indépendant. |
| Action, conflit et liaison, clavier et pointeur | Conserver le brouillon, confirmer le remplacement, vérifier son absence dans B avant liaison puis sa présence, actualiser et resélectionner A. | Suites vertes agrégées, release.test.ts:175–230. Persistance sur stockage jetable après resélection, restauration automatique non démontrée. Listes vides simulées distinctes des données persistées. |
| Projet A, formulaire en erreur | Vérifier contraste, visibilité sans masquage, Tab et Maj+Tab, annonces, accès sans survol et zoom natif à 200 %. | B03 bloqué. Les audits release à l'issue du parcours ne couvrent pas cet état. 16 analyses complémentaires de color-contrast incomplètes sur #edit-description, emptyValue ou elmPartiallyObscured. Aucune violation confirmée. Examiner la description renseignée et le rendu réel avec lecteur d'écran. |

La [procédure](../../cycles/003/validation-manuelle.md) donne accès aux archives pendant au plus 30 minutes. Prévoir après les automatismes une session graphique isolée servant le même paquet. Les installations des essais sont fermées. Le 412 projet simulé dans web/tests/components.test.tsx:319–336 et le conflit d'action réel ne vérifient pas ensemble les effets d'une mise à jour concurrente du projet dans le navigateur. En complément, vérifier sur description renseignée le 412 projet, GET réussi ou indisponible, alerte, Tab puis retour, annulation et réouverture.

## Conception, compatibilité et protections

- SRP, ISP, DIP et KISS. La décision promotion.py:100–155 reste distincte de l'admission et délègue le classement à review.py. Le focus reste local à React. qualify_probe.py:15,106–147 et qualification_metrics.py:142–167 se réimportent pour l'affichage, avec risque de double chargement par python -m. Une extraction des fonctions d'affichage vers le module de mesure simplifierait les substitutions en test.
- OCP et DRY. Le seuil de quatre contrôles de passerelle est dupliqué dans isolation.py:213 et promotion.py:82. En cas d'évolution, partager la constante de confiance en gardant les deux contrôles indépendants et les témoins à trois et quatre cas. LSP et YAGNI. Lecture v1/v2 maintenue sans éligibilité à la promotion, aucune abstraction spéculative coûteuse relevée.
- Compatibilité. L'ADR 002 distingue admission, ordonnancement et décision. La clé étendue de registry.py:73–85,124–147 suit le complément de conception. Pour éviter une tentative unknown lors de la transition de six à huit paramètres, drainer les travaux avant la mise à niveau coordonnée (client.py:10–15,47–58, jenkins/init.groovy:74 et README.md:156). Le JSON status expose trois champs de plus, pipeline, target_ref et target_sha, sans consommateur fermé identifié. Aucune migration Flyway.
- Confidentialité et intégrité. Comptes séparés, réseaux internes et ressources limitées (jenkins/init.groovy:16–20, runner/probe.py:13–27). Contrôles de marqueurs et motifs filtrés. Revérification des paramètres, références, instantanés et empreinte de revue approuvée. Le choix de l'image approuvée relève de l'opérateur (broker.py:283–289 et promotion.py:127–130). Comparer les identifiants immuables approuvés hors candidat avant toute attestation. Aucun nouveau verrou de dépendance, aucune vérification externe.
- Coûts estimés, client.py:72–79,106–132 et registry.py:171–179. Avec P attentes, J jobs et H builds par job, 1 + J GET, une lecture SQL puis P mises à jour, mémoire O(JH) et jusqu'à O(PH) comparaisons par rapprochement. La migration lit les archives sous verrou. Les plafonds de snapshot.py:35–45,159–177 interviennent après capture des sorties de merge-tree. Surveiller mémoire hôte et volume Jenkins, mesurer à 100 et 10 000 builds puis envisager pagination et bornage. Ces pistes de maintenance n'introduisent aucun seuil supplémentaire.
- Robustesse. Un accusé local tardif peut produire un écart négatif avec l'heure de début Jenkins. La lecture de qualification_metrics.py:216–228 suggère un faux rejet si le début de l'agent le précède aussi. Cas à caractériser R03, sans rattachement aux deux refus délibérés des essais.

## Diagnostics statiques

Le [plan](../../cycles/005/plan.json) fixe regressions-v1. [Collecte du coordinateur](../../cycles/005/task-004.md) du 25 décembre, 21 h 11 à 21 h 20, sur deux copies privées contrôlées avant et après. Base et HEAD indiqués plus haut. SHA-256 de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` (1630 fichiers), travail local incluant les huit ajouts CI `61414e1304ca21aeb0c5e76d6cf48784a6fa2bd8cd6a8579c32120632d106f8c` (1735 fichiers). Les documents ultérieurs changent l'empreinte globale. Ne pas réattribuer ces mesures au prochain candidat.

Commandes depuis la racine, Python 3.13.7. `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` puis comparaison de chaque paire privée avec le même outil et la même cible, en remplaçant --snapshot par les deux chemins. Codes de comparaison et compteurs erreurs/avertissements/faibles, puis classes new/worsened/unchanged/improved/resolved. Codes individuels des analyseurs et empreintes des configurations inconnus sauf indication. Seuil ESLint zéro (web/package.json:12). Avertissements de configuration Gradle non ventilés. Les totaux IntelliJ par gravité ci-dessous résultent du tri exploratoire et ne valent pas classement officiel.

| Outil, version et méthode | Couverture référence et candidat | Compteurs référence puis candidat | Code et classes |
|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 compileJava et compileTestJava | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest | 68/68 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| TypeScript 5.9.3, tsc --noEmit --listFiles | 39/39 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| ESLint 10.17.0, eslint . au format JSON | 27/27 chacun | 0/0/0 chacun | 0, 0/0/0/0/0 |
| IntelliJ IU-263.9005.84, inspect.bat Project Default sur racines, sorties 0 et 0 | 444/460 puis 467/483 | 20/127/142 puis 32/151/245 classables | 2, ?/?/?/?/? |

Temurin 25 et caches séparés. Contrôles supplémentaires de verifyModules, verifyRunnerStage, Vite et projection de release.test.ts vers web/tests pour typage et lint (codes 0 de la projection). Seize fichiers IDE sans preuve explicite de couverture de chaque côté (8 XML .idea, 6 scripts Kotlin, verrou npm et OutageAuthorizationService.java). Indexation et plugins à attester. GRAMMAR_ERROR 21 puis 20 et STYLE_SUGGESTION 1 puis 1 non classés. Rapprochement exploratoire de 141 ajouts (12 SQL, 25 avertissements, 104 faibles), 287 stables, deux retraits, aucune variation de gravité appariée. Vérifier notamment le modèle SQL PostgreSQL face au registre SQLite, les types et variables potentiellement non affectées signalés dans le reçu. Aucune correction déduite avant couverture et revue des gravités. La lecture des gardes par qa_statique ne démontre aucun chemin sans affectation sur les sept signaux. Le filtrage des ajouts exécutables, y compris les ajouts CI, ne révèle pas de français.

`python -B tools/validation_summary.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --full` avec un --reports par paire dans l'ordre du tableau. Quatre paires seules, code 0. Cinq paires, code 2, pending, wait sans jeton, quatre appels, zéro réemploi, une attente. Aucune promotion. Aucune relance de la comparaison. Cet audit examine les preuves nouvelles depuis l'édition de 15 h 52. Suspendre la reprise D01 jusqu'à preuve nouvelle, renouveler les cinq paires après stabilisation.

## Reçu des missions v5

Le 25 décembre, heures locales à la minute, même révision que ci-dessus. Missions v5- suivies du nom sans qa_, suffixe 4 pour la seconde revue UI. Contextes neufs sans historique, au plus deux lecteurs simultanés en plus de v5. Plafond de trois minutes par lecteur et 22 minutes pour v5. Git et lectures locales, sans lancement de suite ou d'inspection. Coût et modèle individuels non exposés. Registre contrôlé avant lancement par `python -B tools/workflow.py --missions docs/stories/027/cycles/005/missions.json` (0). Fenêtres regroupées par lots, bornes arrondies. Les contrôles de registre sont indiqués en heures, minutes et secondes.

| Contrôle valide | Missions et fenêtres | Objet et résultat |
|---|---|---|
| 21 h 22 min 14 | perimetre et metier 21 h 22–23 | 28 fichiers et sept critères |
| 21 h 22 min 48 | navigation et accessibilite 21 h 23–24 | Parcours et risques clavier et pointeur |
| 21 h 23 min 42 | regression et architecture 21 h 24–25 | Compatibilité, migration et revue SOLID |
| 21 h 24 min 49 | robustesse et securite 21 h 25–27 | Horodatage R03, reprise et protections |
| 21 h 26 min 07 | performance 21 h 26–27 | N4 et charge de rapprochement |
| 21 h 27 min 02 | couverture 21 h 28–29 | Matrice et tests complémentaires R03 et 412 |
| 21 h 28 min 19 | statique 21 h 29–30 | Cinq outils, gardes des affectations, langue, D01 |
| 21 h 29 min 21 | execution 21 h 30–31 | Reçus et limites de ventilation des suites |
| 21 h 30 min 29 | navigation4 et accessibilite4 21 h 31–32 | Vérification sur reçus et couverture limitée du contraste |
| 21 h 31 min 15 | nonfunctional 21 h 31–32 | Rapprochement des seuils |
| 21 h 31 min 50 | trace et governance 21 h 32–33 | Traçabilité, budget et mandats |
| 21 h 32 min 39 | synthese 21 h 33–34 | Avis indépendant sur la décision |

## Avis indépendants

- qa_nonfunctional confirme N1 partiel, N2 bloqué, N3 favorable sur copies et N4 conforme sur les deux lots sains (cumul maximal 350163 ms sur ces seuls lots). Les deux spécialistes UI confirment les limites de visibilité, de contraste et d'annonces sur les reçus.
- qa_trace rattache quatre causes aux deux éditions précédentes, avec comparaison indirecte au cycle 003. Les essais sur 04899cd et ae27119 permettent de fermer B07 et B08 sur leurs témoins. Le risque R03, relevé par qa_robustesse et priorisé par qa_couverture, reste à confirmer. Tester l'ordre inversé des reçus et la préservation des contrôles négatifs. P1 de planification, aucune cause supplémentaire de NO GO.
- qa_governance confirme la séparation auteur et relecteur, une reprise par tâche 005 et 006 et l'accord après 004. Aucun dépassement de mandat établi. Les horaires agrégés du suivi ne prouvent pas chaque durée ni chaque diff individuel. Isolation technique, frais et appels externes non attestables par le seul registre. Les lecteurs n'ont déclaré aucune écriture produit.
- qa_synthese recommande NO GO et quatre contrôles P0 ouverts. Avis retenu après vérification de l'empreinte et contrôle du registre à 21 h 34 min 08. Les refus sans revue ne prouvent ni le rejet d'une régression ni l'acceptation d'un déplacement. Les réussites sur copies ne remplacent pas la revue du paquet de livraison.

Aucune vague 5 en audit. Les lecteurs n'ont écrit ni code, ni test, ni rapport. v5 consigne le registre, l'index et les fiches. Git diff --check retourne 0, avertissements Git externes de conversion LF vers CRLF sur ci/evidence.py et ci/test_build.py. Aucune modification produit entre les contrôles.

## Rapprochement et fiches ouvertes

B01 et B02 clos au cycle 002. G01 historique, accès réservés au coordinateur. R01, B06 et R02 résolus selon l'[audit 003](../2026-12-25-1034-97325e7/index.md), non revérifiés exhaustivement ici. Aucun indice de récidive.

- B07 résolu dans le périmètre de la tâche 005. Après les [pertes 004](../../cycles/004/focus.md), trois tests ciblés initialement rouges passent et les paquets corrigés conservent le focus, y compris au refus différé et après succès sous charge.
- B08 résolu dans le périmètre de la tâche 006. L'ancienne sonde s'arrêtait au premier échec. La [nouvelle collecte](../../cycles/005/task-006.md) restitue les trois bilans et refuse les deux lots injectés, quel que soit l'ordre.
- B03, B04, B05 et D01 restent ouverts. R03 distingue l'horodatage de l'agent de la conservation des résultats. L'analyse du risque précède la collecte finale afin de ne pas invalider les empreintes en cas de changement. Aucun faux rejet constaté sur les lots sains. Les travaux de diagnostic indépendants restent possibles.

- Blocage externe : oui
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [R03](R03.md) | P1 | à confirmer | fix_outillage | Aucun | Caractériser l'accusé local postérieur au début de l'agent |
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | [R03](R03.md) | Comparer les cinq paires locales stabilisées |
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Attester parcours et mesures du paquet final |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Prouver la décision sur comparaison complète |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md) | Authentifier la revue et la décision sur le même build |

Ces dépendances concernent le futur travail. Le plan du cycle 005 reste figé. Terminer toutes les opérations automatiques, y compris les témoins sur combinaisons et les refus, avant de solliciter une attestation humaine. La demande d'authentification exige ensuite une personne habilitée et des preuves du même build. Les reprises antérieures consommées restent acquises. Aucun lancement de correction ni de cycle.

## Conversion en tâches

Le contrôle initial de validation-tasks-fr a signalé R03 sans tâche et le prérequis R03 absent de 004. Les tâches terminées 001, 002, 005 et 006 restent intactes. Le registre a d'abord refusé les chemins des prompts comme écritures produit. Après distinction des seuls livrables documentaires dans le champ scope, le contrôle du registre a réussi à 21 h 34 min 39 avant délégation. Un seul rédacteur des prompts ouverts, v5-planification.

| Tâche | Origine | Fiches | Après | Responsable et relecture |
|---|---|---|---|---|
| 007 | Création | R03 | 006 terminée | fix_outillage et qa_statique |
| 004 | Réemploi | D01 | 005 et 006 terminées, puis 007 | fix_outillage et qa_statique |
| 003 | Réemploi | B03 et B04 puis B05 | 002 terminée et 004 | story_realisation et qa_nonfunctional |

Première tâche disponible dans le graphe, 007. Vérifier la chronologie de la fixture avant de modifier la sonde. Si le risque est infirmé, restituer la preuve sans changement produit. Le contrôle 004 reste en attente d'éléments nouveaux. La tâche 003 regroupe les contrôles du paquet et les attestations, à réaliser après la phase automatique. Aucun exemple HTTP nécessaire.

Exemple de reprise ciblée après mandat distinct, `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-25-2134-97325e7/R03.md`. Aucun lancement par cet audit.

Le mandat v5-planification a duré environ trois minutes de 21 h 34 à 21 h 37, plafond de cinq minutes. Les trois prompts ont été rapprochés des profils, des paramètres CLI et des signatures. La revue automatique des preuves D01 déjà disponibles reste indépendante de la mise à jour des cinq paires.

Contrôles depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-25-2134-97325e7/index.md --strict` et `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` retournent 0. Cinq fiches attribuées, ordre 007, 004, 003 sans cycle, prochain numéro 008. Les liens relatifs des neuf documents ont été vérifiés. Sept nouvelles pièces (cinq fiches, un index et un prompt), modification des deux prompts ouverts et du registre. Clôture de v5 à 21 h 38, environ 16 minutes. Aucun commit ni publication.

# Story 027 - Audit du 25 décembre 2026 - NO GO

[Story](../../story.md) · [Conception](../../conception.md) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Plan 004 figé](../../cycles/004/plan.json) · [Registre](../../cycles/004/missions.json) · [Édition précédente](../2026-12-25-1034-97325e7/index.md)

Le paquet perd le focus après refus retardé et une fois après enregistrement réussi sous charge. La sonde abandonne la collecte détaillée au premier échec. Corriger et vérifier ces deux cas avant de solliciter une attestation. Les inspections restent partielles et aucune décision positive réelle n'a été authentifiée. Aucune promotion.

## Candidat

Audit v4 unique de la story entière dans `.`, branche story/027-evidence. Base, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. Git status, diff local et diff depuis la base concordent sur 18 modifications suivies (+2252, -176), sans suppression ni renommage, plus 80 pièces de story et huit fichiers CI non suivis au départ. Aucun travail étranger détecté. SHA-256 des 26 fichiers produit et guide, chemins triés suivis de NUL et du digest binaire de chaque contenu, `1a9673c164c31a9cf2e9767fdc28d54a6eccc5c49cbc3ceec00fd1c212d2138b`. Il correspond au cycle 003. Les SHA des applications synthétiques et l'inventaire documentaire #056 sont distincts.

- Admission et migration SQLite dans ci/registry.py:39, source.py:23, client.py:10, snapshot.py:151, jenkins/init.groovy et Jenkinsfile:24. Passages dans broker.py:247, isolation.py:228, runner/probe.py et evidence.py:530,687. Six suites CI, ci/README.md et docs/guides/workflow.md. Aucune évolution REST ni exemple HTTP requis.
- Inclure ci/promotion.py, review.py, qualification_metrics.py, qualify_probe.py, runner/browser.py, runner/browser.config.cjs, runner/release.test.ts et runner/reporter.cjs. La dépendance browser est chargée dès evidence.py:17. Le composant React consommé n'est pas modifié dans ce diff. Le défaut d'usage bloque C3 sans preuve de son introduction par #027.

## Critères et couverture

Les renvois aux tests sont relatifs à ci/. Croisement des [essais 004](../../cycles/004/task-003.md), des [combinaisons](../../cycles/004/combinaisons.md), des [mesures de focus](../../cycles/004/focus.md) et du [complément](../../cycles/004/complement.md).

| Critère | Action et résultat obligatoire | Preuve et limite |
|---|---|---|
| C1 | Conserver tentative, build, pipeline, SHA et rapports même sur échec. Refuser un autre build vert. | evidence.py:358 et test_broker.py:1392. Archive d'échec conservée, deux substitutions vertes refusées. Décision positive B05 manquante. |
| C2 | Tester les deux parents, refuser conflit et changement de pointe. | snapshot.py:151 et test_broker.py:580,592,809. Parents et SHA distincts des trois combinaisons, refus séparé des pointes puis restauration. Vérifié sur témoins. |
| C3 | Qualifier le paquet exact, y compris reprise, focus et seuils. | release.test.ts:71-117. Échec B07, mesures interrompues B08, contrôles humains B03 et IDE D01 incomplets. |
| C4 | Lier critère, commande, versions, durée, empreinte et résultat. Rejeter preuve altérée ou périmée. | evidence.py:409,530 et promotion.py:52. Tentative 48612572, 46 champs de premier niveau et 12 rapports substitués isolément, paquet altéré puis restauration. Le lien entre manifestes peut suffire au refus. B05 reste ouvert. |
| C5 | Lire une erreur puis sa correction hors ligne à 80 et 120 colonnes, distinguer FAIL, BLOCKED et exemption justifiée. | evidence.py:638, test_broker.py:1413,1984. Huit cas retrouvés après correction, refus distincts. Relecture de toutes les tentatives et exemptions sur même build à attester. |
| C6 | Refuser cycle, dépendance interdite, accès direct ou inspection partielle. | promotion.py:69 et test_broker.py:1919. Trois refus réels de frontière au cycle 003. Couverture IDE incomplète. |
| C7 | Sans hook ni SonarQube, refuser nouvelle alerte faible et aggravation, accepter déplacement exact. | review.py:110 et test_broker.py:1940. Classement partiel sur témoins. Trois BLOCKED sans revue ne prouvent pas ces décisions, B04. #059 intervient après intégration. |

Tests complémentaires proposés par qa_couverture. Couvrir les admissions concurrentes et le rejeu (test_ci.py:225,301 et test_build.py:1034), tester séparément réponse rapide et réponse retenue, puis isoler conflit et liaison pour éviter qu'un échec du projet masque ces étapes. Après reprise, exiger une seule nouvelle révision. En intégration N4, inverser l'ordre des tentatives et vérifier que les trois résultats survivent à la première assertion en échec.

## Commandes et seuils

Rapports du coordinateur, commandes depuis la racine, Python 3.13 prévu, Gradle 9.9.4 isolé et JDK 25. Jenkins et PostgreSQL jetables, données synthétiques, images immuables consignées dans [combinaisons](../../cycles/004/combinaisons.md). Aucune nouvelle exécution de suite, inspection, Docker ou navigateur par v4. Le script validate-ui.ps1 reconstruit localement et ne valide pas les octets du paquet Jenkins. Aucune affirmation sur les caches ou les durées non rapportées.

| Contrôle | Code | Observations |
|---|---|---|
| `python -B -m unittest ci.test_broker ci.test_build` | 0 | 83 tests en 2 303,732 s. Ne pas additionner aux 132. |
| Essais synthétiques pipeline 027, main/1 puis main/2 à 4 | CLI 1 puis 2 trois fois | Texte 503 altéré, huit échecs combinés, 47 traces expurgées, échec relu après correction, paquet rejeté retiré. SHA c7a06ea puis 1dae05a, 0e4b0d7, 727c84b. Revue absente sur trois paquets verts. |
| ci.qualification_metrics.concurrency, trois piles, collecte complémentaire extérieure | 1, 1, 0 | Détail initial perdu avant extraction. Au deuxième lot, FAILURE sur 136d4d0c, deux avances rapides SUCCESS. Trois SUCCESS au troisième lot. |
| Historique [Cycle 003](../../cycles/003/task-003.md) `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` et `python -B -m unittest ci.test_cluster` | 0 et 0 | 132 tests en 2464,613 s et 3 en 125,829 s. Historique de non-régression. |
| Historique [Qualification 003](../../cycles/003/qualification.md) `python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --copies 2` puis option --boundaries | 0 et 0 | Deux paquets et trois refus. Les réussites antérieures ne lèvent pas les échecs récents. |

| Seuil | Résultat et décision |
|---|---|
| N1 | Refus des substitutions et restauration sur 48612572, puis échange séparé d'un paquet et d'un rapport vert entre 48612572 et 97050d12, empreintes non recalculées. Aucune fuite ni ressource résiduelle signalée. Relecture exhaustive après nettoyage et accord authentifié manquants. |
| N2 | Trois refus architecturaux sur quatre refus attendus au total. Cible 879e5b3, témoins weak, move, worse. Quatre outils courants sans signal (68/68/39/28 sources). Profil expérimental ESLint distinct, un déplacement inchangé et une aggravation. PyShadowingNamesInspection faible uniquement sur weak. IDE 446/462 sur chacun des cinq projets, code 0 insuffisant. Voir les SHA complets et empreintes des inventaires dans combinaisons. |
| N3 | Échec sur le paquet combiné et sur les observations complémentaires ci-dessous. Builds main/2 à 4, durées navigateur 44764, 44508 et 44815 ms, amplitude 307 ms. |
| N4 | Dernier lot seulement, trois demandes sur deux branches après reprise de l'observateur. Détections 63/100/61 ms sous 60 s, collecte 88/56/65 ms, sommes des étapes 287503/170288/165984 ms, Jenkins 324111/199712/188210 ms sous 1800000 ms, amplitude 135901 ms. Pic 1 par branche et 2 total. Zéro résidu ou marqueur. Deux premiers lots incomplets, mesures B08 à fiabiliser. |

Quotas par runner de 4 CPU, 8 Gio et 10 Gio temporaires. Limitation CPU observée, aucun OOM ni franchissement mémoire ou processus dans les échantillons. Aucune conclusion continue sur la saturation hôte. Surveiller les intervalles réels, les délais de file, les durées de fusion, les interruptions et la collecte avant démontage.

## Parcours UI

Chromium isolé, Playwright 1.66.1, axe et adaptateur 4.14.1. Sur les trois paquets verts de la série main, 47 cas et 14 contrôles axe chacun, zéro violation, analyse incomplète ou trace manquante dans cette suite. Les contrôles complémentaires ciblent un autre état. Vérification sur reçus, pas de DOM brut ni de results.json ou html/index.html général fournis.

| Écran, état, saisie | Étapes et attendu | Résultat |
|---|---|---|
| Projet A, clavier puis pointeur, largeurs CSS 1280, 390, 320, 640 | Sélectionner, modifier, annuler, rouvrir, déclencher un PATCH 503 simulé. Conserver saisie, révision, alerte et focus visible avant nouvelle interaction. | Alerte et brouillon couverts, release.test.ts:71-75. Échec majeur B07, BODY 16/16 à 300 ms et 1/24 sans délai imposé. À 640 × 400, bouton parfois hors fenêtre, y compris sans perte de focus. |
| Même projet, nouvelle tentative, double clic au pointeur | Un seul PATCH de reprise, confirmation Project saved. puis focus sur Edit Project. | Échec à 320 px ligne 109, BODY sans passage détecté par le bouton, cas 548c30c8 en 5484 ms, 39 étapes expurgées, 47 traces et 13 contrôles axe sur ce paquet. Premier échec concurrent sans cause précise. Succès isolés et dernier lot vert insuffisants. |
| Action et conflit, clavier et pointeur aux mêmes largeurs | Garder le brouillon, lier à B, revenir à A, actualiser et resélectionner. | Vérifié sur suites vertes agrégées, lignes 118-162. Persistance sur stockage jetable après resélection. Restauration automatique non démontrée. Listes vides simulées distinctes du stockage. |
| Formulaire en erreur, description vide puis renseignée | Contraste, visibilité, annonces, ordre de Tab et Maj+Tab, activation et sortie sans survol. | 40 analyses incomplètes de color-contrast sur #edit-description, emptyValue ou elmPartiallyObscured, zéro violation remontée. Vérification humaine B03 bloquée pour contraste, lecteur d'écran et zoom natif 200 %. Simulation CSS distincte. Aucune certification WCAG. |

La [procédure humaine](../../cycles/003/validation-manuelle.md) offre une fenêtre d'archives de 30 minutes. Prévoir ultérieurement une session graphique isolée servant le même paquet. Ne pas réutiliser les installations fermées ni produire d'attestation rétrospective.

## Conception et compatibilité

- SRP, ISP, DIP et KISS. Admission et rejeu isolés dans registry.py:82,124-179, combinaison dans snapshot.py:151-189, consultation dans evidence.py:530, décision dans promotion.py:100-155 et comparaison dans review.py:110-148. La sonde dépend des auxiliaires de test, collecte et assertions sont couplées (qualification_metrics.py:15,74-81,133-135). Au premier échec, qualify_probe.py:186-188 quitte avant la consultation. Séparer lecture et verdict, B08. Le spécialiste performance juge l'impact sur la mesure moyen. Son caractère obligatoire et la perte effective justifient P0.
- OCP, LSP, DRY et YAGNI. Catalogue TOOLS et contrôle partagé browser.complete. Lecture historique v1/v2 conservée sans promotion 026 (test_broker.py:2013). Aucune abstraction spéculative coûteuse relevée. Migration SQLite v4 vers v5 et paramètres additionnels 027, déploiement coordonné après drainage selon ci/README.md. Aligner l'ADR 002 sur la paire de cible lors d'une livraison.
- Robustesse et confidentialité. Admission transactionnelle, réconciliation et reprise du nettoyage (broker.py:194-196), motifs publics filtrés (evidence.py:624-636), identité et empreintes revérifiées (promotion.py:52-63,100-145). Réserve moyenne sur la portée du contrôle de séparation, limité aux runners simultanés (qualification_metrics.py:52-56). Vérifier également l'isolement des applications et navigateurs avant d'attester crossAccess nul. Aucun changement de verrou de dépendance.
- Performance estimée, client.py:106-120. Une requête de file plus J requêtes pour J jobs, mémoire proportionnelle à la file et aux builds, balayage répété par attente. Surveiller volume, latence, mémoire et limitation CPU. En complément facultatif, comparer 100 et 10 000 builds et tester admissions simultanées, perte de réponse puis interruption pendant publication. Attendre une admission initiale, aucun résidu et aucun succès sur archive partielle.

## Diagnostics statiques

[Collecte du coordinateur](../../cycles/004/task-004.md) sous regressions-v1 le 25 décembre, 13 h 51 à 13 h 58. Même HEAD que ci-dessus. SHA-256 de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347` (1630 fichiers), travail local `9449157c695775bae7fcd7e9c98f713fd5b4977d03d71c4aa553782b208c447d` (1713 fichiers). Contrôle des blobs avant et après. Les reçus ultérieurs changent le candidat global. Aucune réattribution à cette édition.

Lecture des paires normalisées privées ref et can, portée all-project-sources. Profils identiques dans chaque paire, préfixes SHA-256 ci-dessous. Compteurs erreurs/avertissements/faibles, puis classes new/worsened/unchanged/improved/resolved. Codes de comparaison par diagnostics.py. Les codes individuels des analyseurs non consignés séparément restent inconnus.

| Outil, version et méthode | Couverture référence et candidat | Profil | Compteurs | Code et classes |
|---|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 compileJava et compileTestJava | 68/68 chacun | b9404028b194 | 0/0/0 chacun | 0, 0/0/0/0/0 |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest XML | 68/68 chacun | 1323024f1bb6 | 0/0/0 chacun | 0, 0/0/0/0/0 |
| TypeScript 5.9.3, tsc --noEmit --pretty false --listFiles | 39/39 chacun | d58206cbfcff | 0/0/0 chacun | 0, 0/0/0/0/0 |
| ESLint 10.17.0, eslint . --report-unused-disable-directives --max-warnings 0 --format json | 27/27 chacun | 0b0fde30be3e | 0/0/0 chacun | 0, 0/0/0/0/0 |
| IntelliJ IU-263.9005.84, inspect.bat Project Default sur racines, sorties 0 et 0 | 444/460 puis 464/480 | a8c3a0f70540 | 21/133/146 puis 32/149/234 classables | 2, ?/?/?/?/? |

Temurin 25 et caches séparés. Contrôles complémentaires tsconfig.node.json et copie identique de release.test.ts projetée dans web/tests côté candidat, typage et lint 0. Seize chemins IDE sans couverture explicite de chaque côté (8 XML .idea, 6 scripts Kotlin, verrou npm et OutageAuthorizationService.java). GRAMMAR_ERROR 17 puis 19 et STYLE_SUGGESTION 1 puis 1 non classés. Rapprochement exploratoire 127 ajouts (11 SQL, 23 avertissements, 93 faibles), 288 stables, 12 retraits, aucune variation de gravité appariée. Aucune correction déduite avant couverture, vérification du modèle et revue des niveaux.

`python -B tools/validation_summary.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --full` avec un --reports par paire dans l'ordre du tableau. Quatre paires seules, code 0. Cinq paires, code 2, verdict pending, action wait sans jeton, promotion false. Relecture de summary15.json, 4 appels, 0 réemploi, 1 attente, empreintes des quatre rapports publiés vérifiées. Aucune relance. Cet audit examine les preuves nouvelles de 14 h à 15 h 39. Suspendre la reprise D01 jusqu'à preuve nouvelle, renouveler les cinq paires après stabilisation. Aucun contournement par exclusion ni déduction de succès d'un autre contrôle.

## Reçu des missions v4

25 décembre 2026, heures locales à la minute, même révision et périmètre que ci-dessus. Missions v4- suivies du nom sans qa_, suffixe 4 pour la seconde passe UI. Contextes neufs sans historique, deux lecteurs simultanés au plus en plus de v4. Plafond déclaré de quatre minutes pour chaque lecteur, 22 minutes pour v4. Git et lectures locales, sans lancement de suite ou d'inspection. Coût et modèle individuels non exposés. Le registre a été contrôlé avant les lots par `python -B tools/workflow.py --missions docs/stories/027/cycles/004/missions.json` (0). Les horaires regroupent les missions chevauchantes. Une fenêtre dans la même minute dure moins d'une minute.

| Contrôle valide | Missions et fenêtres | Objet et résultat |
|---|---|---|
| 15 h 40 min 43 | perimetre et metier 15 h 40 à 42 | 26 fichiers et 7 critères, révision confirmée |
| 15 h 41 min 44 | navigation et accessibilite 15 h 42 | Scénarios erreur, succès, persistance, visibilité et annonces |
| 15 h 42 min 25 | regression et architecture 15 h 42 à 44 | Compatibilité, SOLID et collecte, B07 et B08 |
| 15 h 43 min 58 | robustesse et securite 15 h 44 à 45 | Reprise, séparation, confidentialité et contrôles négatifs |
| 15 h 44 min 56 | performance 15 h 45 à 46 | Seuils et coût de réconciliation |
| 15 h 46 min 00 | couverture 15 h 46 à 47 | Matrice C1 à C7 et tests de régression proposés |
| 15 h 47 min 09 | statique 15 h 47 à 48 | Cinq outils, aucune anomalie de langue détectée dans ci/ y compris les ajouts. Avertissements de configuration Gradle non vérifiés. |
| 15 h 47 min 42 | execution 15 h 48 à 49 | Empreinte stable, sauts non précisés pour les 83 tests. Aucun saut signalé sur 132. Cas conditionnel Windows test_broker.py:126. |
| 15 h 48 min 42 | navigation4 et accessibilite4 15 h 49 à 50 | Vérification sur reçus, perte de focus et contraste incomplet confirmés. |
| 15 h 49 min 38 | nonfunctional 15 h 50 à 51 | Relecture des seuils N1 à N4 |
| 15 h 50 min 25 | trace et governance 15 h 50 à 51 | Rapprochement des causes et mandats |
| 15 h 51 min 39 | synthese 15 h 51 à 52 | Avis indépendant sur la décision |

## Avis indépendants

- qa_nonfunctional confirme N1 partiel, N2 bloqué, N3 en échec et N4 conforme sur le troisième lot seulement. qa_navigation et qa_accessibilite distinguent la perte de repère dès le refus du retour après succès. La nouvelle tentative peut aboutir malgré le défaut. La visibilité du focus et son ordre restent à contrôler séparément.
- qa_trace confirme l'empreinte, les limites des substitutions réelles et quatre blocages récurrents depuis 002 et 003, auxquels s'ajoutent le focus et la collecte interrompue.
- qa_governance relève une réserve mineure. Les chemins de prévol réservés à a4 et d4 n'ont pas servi. Les lecteurs v4 déclarent paths vide. Aucun dépassement observé. Coût, isolation technique, appels externes et chronologie détaillée non attestables par le seul registre. Les mandats n4 et s4 sont distincts des auteurs.
- qa_synthese recommande NO GO avec blocage externe, avis retenu après contrôle du registre et de l'empreinte. Les réussites du cycle 003 ne compensent pas les échecs du cycle 004. Les substitutions refusées ne prouvent aucun PASS réel.

Aucune vague 5 en audit. Les lecteurs n'ont écrit ni code, ni test, ni rapport. v4 consigne le registre et produit l'index et les fiches. Git diff --check retourne 0, avertissements Git externes de conversion LF vers CRLF sur ci/evidence.py et ci/test_build.py. Aucune modification produit entre les contrôles.

## Rapprochement et fiches ouvertes

B01 et B02 clos au cycle 002. G01 historique, accès réservés au coordinateur. R01 (motif public), B06 (migration) et R02 (filtrage et intégrité) résolus selon l'[audit 003](../2026-12-25-1034-97325e7/index.md), non revérifiés exhaustivement ici. Aucun indice de récidive. B03, B04, B05 et D01 restent ouverts depuis les deux derniers audits. B07 isole le défaut de focus de la vérification humaine B03. B08 traite la collecte de la sonde, distincte des comparaisons D01. Aucun changement de code ou de test pendant cet audit.

- Blocage externe : oui
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable
- Cause stable : ui.project.save-focus-lost
- Cause stable : ci.qualification.failure-collection-interrupted

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B07](B07.md) | P0 | à corriger | fix_accessibilite | Aucun | Conserver un focus visible après refus et succès |
| [B08](B08.md) | P0 | à corriger | fix_outillage | Aucun | Collecter les trois résultats même en échec |
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | [B07](B07.md), [B08](B08.md) | Comparer les cinq paires locales stabilisées |
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Attester parcours et mesures du paquet final |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | [D01](D01.md) | Prouver la décision sur comparaison complète |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md) | Authentifier la revue et la décision sur le même build |

Ces dépendances organisent les travaux futurs. Le plan du cycle 004 reste figé avec l'ancien ordre. D01 précède désormais les attestations et ne dépend plus de B05. Les diagnostics indépendants restent possibles. Pour 003, réaliser toutes les opérations automatiques restantes avant toute revue humaine, y compris les témoins sur combinaisons. L'authentification exige ensuite une personne habilitée et des preuves du même build. Les deux corrections sont indépendantes, à exécuter en série après mandat distinct. La reprise antérieure de 003 reste consommée. Aucun nouveau cycle.

## Conversion en tâches

Le contrôle initial de validation-tasks-fr a détecté deux liens historiques en première colonne, désormais identifiés comme historiques. Après ce changement de présentation, il a signalé l'écart attendu entre les nouveaux prérequis D01 et l'ancienne tâche 004. Les tâches terminées 001 et 002 restent intactes. Aucun numéro réutilisé pour une autre cause.

| Tâche | Origine | Fiches | Après | Responsable et relecture |
|---|---|---|---|---|
| 005 | Création | B07 | 002 terminée | fix_accessibilite et qa_accessibilite |
| 006 | Création | B08 | 002 terminée | fix_outillage et qa_statique |
| 004 | Réemploi | D01 | 005 et 006 | fix_outillage et qa_statique |
| 003 | Réemploi | B03 et B04 puis B05 | 002 terminée et 004 | story_realisation et qa_nonfunctional |

Première tâche disponible dans le graphe, 005. La 006 est également indépendante. La collecte anticipée de 004 n'autorise ni réutilisation des anciennes empreintes ni relance automatique de la comparaison en attente. Aucun lancement, renommage, commit ou publication. Une reprise ciblée possible après mandat distinct est `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-25-1552-97325e7/B07.md`.

Registre vérifié à 15 h 52 min 43. v4-planification, de 15 h 53 à 15 h 55, seul rédacteur des prompts 003 à 006. Les commandes et signatures ont été rapprochées des points d'entrée et du verrouillage de l'inventaire Playwright. Aucun exemple HTTP nécessaire.

Contrôles depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-25-1552-97325e7/index.md --strict` et `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` retournent 0. Six fiches attribuées, profils présents et concordants, ordre 005, 006, 004, 003 sans cycle, prochain numéro 007. Les liens relatifs des onze documents ont été vérifiés. Clôture de la mission v4 à 15 h 56, environ 16 minutes. Index Git vide, même branche et empreinte des 26 fichiers. Neuf nouveaux documents, six fiches, un index et deux prompts. Modifications limitées au registre et aux prompts ouverts 003 et 004 en complément de ces créations.

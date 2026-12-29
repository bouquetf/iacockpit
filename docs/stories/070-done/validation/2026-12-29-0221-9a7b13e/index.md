# Story 070, audit du cycle 003 - GO avec réserves

Les six critères sont couverts pour Jenkins exclusivement local, sans exposition extérieure. B09 est dispensé et non vérifié. M02 concerne la version du registre indiquée dans le guide de migration jetable. Aucune promotion réelle, fusion ou installation personnelle validée.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M02](M02.md) | P3 | à corriger | story_realisation | Aucune fiche | Aligner les indications de migration jetable sur le registre v7 |

La fiche M02 est facultative pour le verdict de la story. B09 est une réserve acceptée dans le périmètre actuel, sans tâche de reprise.

## Cible et provenance

Audit local du 29 décembre 2026 à partir de 02 h 21, [story entière](../../story.md), tâches 001 à 007, branche story/070 sous .worktrees/070. Base, ancêtre et HEAD 9a7b13e6b45c4e80c31c3ef6788a1855d1164934. Index Git vide, 32 fichiers suivis modifiés (+2099, −349), 71 non suivis avant ce dossier. Inclure impérativement ci/sync.py, ci/test_sync.py et ci/test_qualification.py lors de la livraison. Les 68 autres fichiers initiaux non suivis relèvent de la story. Les cinq changements de skills et une partie du guide workflow proviennent de la reprise du workflow déjà intégrée séparément selon le [suivi](../../cycles/003/suivi.md). Les réconcilier avant livraison. Pas de modification Java, OpenAPI, client généré, schéma PostgreSQL ou module applicatif supplémentaire.

Réservation 37, empreinte a396897cf4258a8b5000767ce3c4d424a0229a026b4eeee129c4c35a5481ccfb, copie synthétique 2b2dfa73d2bd22cf291c0a5c4d0bd6677eb96133. Preuves privées dans build/070/c3/q004b sauf indication. source.json, reserved-input.json et end-check.json couvrent 102 fichiers et 265 entrées. Recalcul SHA-256 lors de cet audit, 167/167 application et 29/29 qualité identiques, trois écarts de suivi sur 69 entrées, également dans les 102 fichiers. Il s’agit du registre, du suivi de cycle et du renommage de 004 à contenu inchangé (SHA-256 e218762cb8ccff1c9cd12bfd072f07fdc6bf8a7910e6c6abd9ee6a3831bc0f14). Les reçus ultérieurs et cet audit modifient l’empreinte globale. Pas de qualification de branche distante, de l’instance permanente ou d’une promotion réelle. Approbation TEST simulée.

## Critères et observations

Sources [CI/CD](../../../../specification/ci-cd-locale.md), [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md), [stratégie](../../non-fonctionnel.md), [qualité](../../qualite.md). Les chemins de test CI sont relatifs à ci/.

| Critère et tâches | Attendu et risque | Observation et preuve |
|---|---|---|
| C1 002 004 | Deux jobs de confiance réappliqués sans doublon | iacockpit-branches et iacockpit-master, témoin candidat ignoré, jenkins/init.groovy lignes 138–174 et test_cluster.py 230, 677–700. |
| C2 001 002 004 006 | Synchroniser les références autorisées et refuser avant attribution | Origine, SHA, rôle et routage contrôlés, sync.py 32–76, test_sync.py 183–215, cluster.log 457, 584, 804. Réserve B09 ci-dessous. |
| C3 002 004 005 | Éviter les doublons, revalider une paire revenue, relier la relance et bloquer le conflit | Après perte de réponse et redémarrage, cible seule puis retour A→B→A, une admission pour huit notifications. Accord périmé refusé, test_sync.py 77–146, test_deployment.py 450 et [005](../../cycles/003/task-005.md). |
| C4 002 004 007 | Montrer les étapes, bloquer test rouge, contrôle absent, conflit et sonde | Étapes source et combinée dans jenkins/Jenkinsfile 30–97, graphe test_cluster.py 291. Diagnostic Gradle réparé et testé, test_build.py 759, qualification-verified.json 638–660, 1257–1275. Parcours ci-dessous. |
| C5 003 004 005 007 | Vérifier les reçus et préserver TEST saine | Cinq archives revues, substitution et omission refusées, panne de santé sur 0c803e1f sans perte de la dernière instance saine. promotion.py 107–185 et qualification.log 4–5, 182. |
| C6 003 004 | Nouvelle archive au SHA intégré | Squash f5a9818a, paquet master 685cec99 distinct de la combinaison be64e962 et du paquet 297ab5fd. Reçu de branche refusé. qualification-verified.json 3–20, 638–660. Même chemin par pointe après rebase, rebase non simulé séparément. |

## Mesures et traçabilité

| Exigences | Critères et tâches | Attendu, observation et preuve |
|---|---|---|
| NFR-C-002, NFR-C-003 | C1–C3, 002 004 005 | Un actif par branche, deux au total. Sur trois intervalles complets, main et review simultanés puis main après libération, pic deux. concurrent.log 115–163 et cluster.log 534 pour les rôles. Sur les quatre admissions du cluster, master et la relance de story/070 se chevauchent de 3 883 ms, pic deux. Ces quatre admissions ne qualifient aucun paquet. |
| NFR-C-006, NFR-C-007 | C2–C6, 001–007 | Relier dépôt, ref, SHA, parents, cible, version, tentative, build, rapports et tar. Vérification des manifestes et rejets dans qualification-verified.json et test_qualification.py 331–345, 445–459. Fraîcheur B08 rétablie. Seul B09 dispensé. |
| NFR-C-008 | C4–C5, 002–004 007 | Diagnostic relisible après nettoyage, zéro marqueur divulgué. qualification.log 238–244, test_qualification.py 462–481 et concurrent.log 115. |
| NFR-C-010, NFR-C-011 | C1–C6, 001–004 | Aucun accès croisé échantillonné, inventaires globaux de conteneurs avant/après identiques, inventaire ciblé TEST incluant réseaux et volumes sans résidu. before.txt, after.txt, concurrent.log 115–163 et qualification.log 238, ci/probe_deployment.py 56–63. |

Recommandations C1, C4, C5, C9. Trois détections en 61, 197 et 55 ms sur 60 s visées, cumul de 217,030 à 319,843 s sur 1 800 s. Runner au plus 4,03 CPU échantillonnés pour 4 visés, 2,69 Gio de mémoire et 0,84 Gio temporaires pour 8 et 10 Gio. Contrôles de lecture à 80 et 120 colonnes. Pics intermédiaires inconnus. C12 et C13 non retenus. Surveiller la durée du rapprochement de la file et de tout l’historique Jenkins, le scan SQLite de 100 000 entrées mesuré à 4,5–5,7 ms en mémoire dans build/070/c3/scan.log, les tentatives unknown et le délai des agents. Pas de seuil obligatoire supplémentaire.

## Parcours navigateur

Chromium Playwright 1.66.1, axe 4.14.1. [007](../../cycles/003/task-007.md), build/validation/iac-ui-cca310a6db54/results.json et html/index.html, dossier artifacts/ui-retry-a-lost-project-link-response-by-keyboard-at-320px-chromium/trace.zip, événements dans 1-trace.trace. Trace de la suite isolée distincte des preuves de paquets. SHA-256 de results.json 31e42862e46e9e81233c71577ac0320c5dccaf2a45a9659836638d6929e2753f.

| Écran, état, saisie | Action et résultat vérifié | Observation |
|---|---|---|
| Edit Review, 320 × 800, clavier | Link to another project, Tab, flèche, Tab, Entrée sur Confirm Link. Après 204 perdu, alerte textuelle visible et focalisée, sélection intacte, aucun succès prématuré | web/tests/e2e/ui.test.ts 687–775, build/070/c3/a737/link-focus.json et image à 108322 ms. |
| Même écran, reprise | Six Tab, Entrée, requêtes identiques avec cible, clé non vide et If-Match, deuxième 204. Alerte retirée, statut « Action linked to the selected project. », focus sur « Create New Action » | Contours visibles à 108406 et 108422 ms. Après actualisation et resélection une occurrence et une seule révision supplémentaire. |
| Projets et actions sur poste, pointeur et clavier | Sélectionner, annuler, changer de projet, sauvegarder et recharger | workflow.test.ts 298–449, parcours du paquet. Persistance après resélection. Ne pas déduire une restauration automatique de la sélection. |

NFR-A-001, NFR-A-002, NFR-A-003, NFR-A-004 et NFR-A-005, C4–C5 007. Navigation sans souris sur la transition modifiée, noms et rôles des contrôles vérifiés par Playwright, alerte textuelle explicite sur la perte de réponse mais technique et sans conseil de reprise. Contour dégagé sur les images citées. Contraste calculé par luminance relative entre #da1e28 et #fff1f1 de .error-message dans web/src/index.css, 4,551:1 pour 4,5 requis. NFR-A-011, 15 audits axe par paquet, zéro violation ou incomplet, comme au cycle précédent. Aucun audit axe dédié à l’alerte B10. Pas de changement de balisage ou de couleur.

NFR-E-001, NFR-E-005, NFR-E-006 et NFR-E-007, C4–C5 004 007. Poste de travail couvert par la suite, brouillon et sélection préservés, état pending et rejeu exact contrôlés par action-form.test.tsx et le parcours ci-dessus. La liste de projets de B10 est simulée avec deux projets créés par API. Mutation et relecture utilisent le stockage réel. Les vues de liste vide simulée ne prouvent pas la persistance.

Les trois paquets PASS de qualification-verified.json, lignes 441, 1083 et 1715 pour B10, ont chacun 48 succès, 48 empreintes de traces et 15 audits axe. Les paquets concurrents da1ffff4, 1d8bfca8 et a556b2cd affichent chacun 48/48, 15 audits axe, zéro violation, incomplet ou trace manquante. Les captures détaillées build/070/c3/v703/*.jpg et la pièce link-focus concernent uniquement la suite isolée. Aucun transfert entre paquets. Les appels initiaux par nom ne démontrent pas le chemin intégral depuis le chargement. Autres largeurs et pointeur sur ce cas précis, zoom natif et annonces vocales non établis. Ces explorations ne sont pas exigées par 007. Aucune certification WCAG.

## Contrôles et diagnostics

[Plan figé](../../cycles/003/plan.json) errors-v1. Depuis la racine, journaux de build/070/c3. Exécutions reprises à contenu identique selon [004](../../cycles/003/task-004.md) et [007](../../cycles/003/task-007.md). Les échecs antérieurs restent dans le suivi. Aucune suite Docker relancée.

| Commande ou méthode | Code et résultats |
|---|---|
| python -B build/070/c3/q004b/run.py, commandes exactes dans q004b/runs.jsonl | 0 sur chaque commande de la copie. Préparation fast.log 75 tests, cible de synchronisation target.log 1 test. |
| python -B -m unittest -v, sélection q004b/cluster.json et ci.test_build | 0, 26/26 en 2 730,224 s, cluster.log 2074–2076. Seule exclusion B09. |
| python -B -m unittest -v ci.test_qualification | 0, 6/6 en 1 187,518 s, qualification.log 242–244, qualification-verified.json. |
| python -B -m ci.qualify_probe 2b2dfa73d2bd22cf291c0a5c4d0bd6677eb96133 --concurrency | 0, trois PASS et trois intervalles complets dans concurrent.log. |
| npm.cmd --prefix web test et sélection -- tests/action-form.test.tsx | 0, 98 tests sur 13 fichiers. Régression 15/16 avant (code 1), 16/16 après (0), a737/regression-before.log et regression-after.log. |
| web/scripts/validate-ui.ps1 | Première invocation interrompue sans rapport, seconde code 0, 48/48 sans instabilité ni omission, a737/ui2.log. |

Diagnostics Q1 sur base 9a7b13e et worktree modifié. Les rapports locaux build/070/c3/v703 ont été transcrits des journaux de commandes réussies et sans diagnostic, après contrôle des fichiers couverts, des versions installées, des entrées web de la réservation ou de l’identité Git. Ils ne constituent pas une nouvelle exécution. Empreintes du cliché avant rédaction du rapport, référence 81d8defa9471cb3c9f968bbdc81d4fba9bc940da0f591536d302680912eb381a et candidat c05f80c0703ee4433323cc2f6049f7e9e1da45b3cbcdc268b666a21122d006c7. `python -B tools/validation_summary.py --target 9a7b13e --policy errors-v1 --reports build/070/c3/v703/typescript-reference.json build/070/c3/v703/typescript-candidate.json --reports build/070/c3/v703/eslint-reference.json build/070/c3/v703/eslint-candidate.json` code 0, pass, deux appels, aucun réemploi, aucune attente, promotion false. Le présent dossier change le cliché global. Collecter à nouveau pour une livraison.

| Outil, méthode et couverture | Code, erreurs, avertissements et limites |
|---|---|
| TypeScript 5.9.3, npm.cmd --prefix web run check, 59 fichiers, tsc --noEmit | 0 des deux côtés, zéro erreur ou avertissement, web-reference/check.log et a737/check.log, comparaison f75697c4 sous build/validation/comparisons. |
| ESLint 10.17.0, npm.cmd --prefix web run lint, 41 fichiers, eslint . --report-unused-disable-directives | 0 des deux côtés, zéro erreur ou avertissement, web-reference/lint.log et a737/lint.log, comparaison 04024033. |
| Python 3.13.7 et PyYAML 6.0.3, compilation en mémoire 19 fichiers CI, lecture 2 JSON et compose.yaml | 0, zéro erreur ou avertissement. Changements de code, tests et commentaires en anglais. |
| Jenkins, Groovy et Pipeline | Exécution via cluster.log, pas d’échec de compilation, avertissements inconnus. Groovy et Ruff absents du PATH local. |
| Gradle 9.9.4 JDK 25, Checkstyle, quick et contract de ci/runner/step.sh | compileJava, compileTestJava, checkstyleMain, checkstyleTest, verifyModules et contrôles web inclus. Six quick.json PASS code 0, chacun avec un staticWarnings, répartition inconnue. Un BLOCKED de conflit attendu. Lecture limitée aux compteurs dans q004b/source/build/070/qualification-337033b79cca4bf6aa0a01880854a089. Pas d’erreur établie sur les passes vertes. Pas de comparaison Java dédiée, aucune entrée Java ou configuration de contrôle Java modifiée. XML et cache internes non audités séparément. |
| JetBrains, inspection facultative | Non mesurée. Profil et couverture non attestés, compteurs inconnus y compris faibles. |

## Conception et autres exigences

NFR-Q-001 et NFR-Q-006, diagnostics ci-dessus et revue de conception. SRP et DIP, service.py 50–59 orchestre, sync.py 58–95 isole Git, registry.py 155–206 décide et persiste. Dépendance directe à synchronize testée. OCP et DRY, règle de cible vide de master répétée dans source.py 71–77 et registry.py 175. Une factorisation dans Config limiterait les divergences avec promotion.py 92–104. LSP et ISP, aucun sous-type interchangeable ajouté, les consommateurs distinguent les pointes synchronisées et le mode local. KISS et YAGNI, ActionForm.tsx 174–178 réagit au montage de l’alerte sans état additionnel. Les barrières indépendantes de Jenkins sont justifiées par la [conception](../../conception.md).

NFR-Q-007, C4 004, verifyModules et contrat du paquet, pas de nouvelle frontière métier. NFR-Q-009, C2–C5 004–007, avant et après dans les reçus, sauf B09 explicitement dispensé. Q2–Q5 recommandées, Q8 exclue.

NFR-S-001, NFR-S-002, NFR-S-004, NFR-S-006, C1–C6 001–006, refus avant attribution, corrélation des tentatives et preuves, absence de marqueur et isolation synthétique par les tests de cluster et qualification. NFR-S-003 et NFR-S-007 sans modification des droits projet ou de la passerelle. NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005, C3–C5 002–005 007, perte d’accusé, reprise après redémarrage, concurrence, conflit et préservation de TEST dans les lignes correspondantes. Aucun changement de transaction PostgreSQL.

NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 et NFR-W-005, périmètre et arbitrage utilisateur documentés, explorations isolées. NFR-W-007 et NFR-W-008, reçus ciblés et exécution finale rapprochés par empreintes. NFR-W-009, aucun défaut antérieur hors périmètre démontré à ajouter. Aucun nouveau seuil de latence ou d’accessibilité.

## Historique et réserves

Dans l’[édition précédente](../2026-12-28-2047-9a7b13e/index.md), B06 est maintenant couvert par 004, les trois fins sont complètes. B08 traité en 005, déduplication et accord réévalués après retour. B10 traité en 007 et confirmé sur paquets. [B09](../2026-12-28-2047-9a7b13e/B09.md) en [006](../../cycles/003/task-006.md) est dispensé et **non vérifié après correction**, exclusivement pour Jenkins local sans exposition extérieure. Aucune reprise du contrôle interrompu. Le risque d’attribution après retrait ou expiration pendant l’attente demeure. Réexaminer avant tout élargissement.

[Première édition](../2026-12-28-1628-9a7b13e/index.md). B01 et B02, mesures de délai historiques non répétées, graphe et motifs revus par le cluster. B03 à B05, cible master vide, décision et refus d’archive contrôlés à nouveau. M01 infirmé en simulation au cycle précédent. B07, exemples de routage vérifiés dans test_qualification.py. M02 concerne la version du registre passée à v7 en 005, distincte du routage. La migration permanente relève de #071 et les prérequis de l’installation neuve figurent déjà au début du guide. L’écart documentaire est secondaire.

## Reçu des missions indépendantes

[Registre](missions.json), rôles qa_ avec identifiants locaux v703 suivis du suffixe du rôle. Tous sur le candidat local décrit ci-dessus. Contextes distincts sans historique, reprise des deux mêmes lecteurs UI en vague 4. Modèle exact et coûts non exposés. Lecture seule des sources, git, PowerShell et Python, aucune modification produit ou d’un test. Temps locaux arrondis par lot, missions bornées à cinq minutes. Le coordinateur a produit les comparaisons et les cinq extraits de trace sous build/070/c3/v703, les comparaisons locales sous build/validation et le dossier d’audit. Aucun changement de branche ou publication.

| Vague et créneau | Agents et objet | Résultat et limites |
|---|---|---|
| 1, 02 h 21–02 h 23 | perimetre et metier, changements Git et C1–C6 | Couverture favorable, préserver les fichiers non suivis indispensables. |
| 2, 02 h 23–02 h 24 | navigation et accessibilite, préparation B10 | Perte du 204 et retour du focus, maintien de la cible et de la révision. |
| 2, 02 h 24–02 h 25 | regression et architecture, compatibilité et conception | Version de migration erronée M02, cible master et coût de duplication. |
| 2, 02 h 25–02 h 27 | robustesse, performance et securite, rejeu, charge et garanties défensives | Aucun blocage démontré. Surveiller les verrous Git après arrêt et le coût de consultation. B09 hors mandat. |
| 3, 02 h 27–02 h 28 | couverture, risques et assertions C1–C6 | Couverture favorable, ordre de la liste de projets simulé et pièce détaillée de focus locale seulement. |
| 4, 02 h 28–02 h 29 | statique, diagnostics et langue | Vérifications rapides et comparaison conformes dans les périmètres décrits. |
| 4, 02 h 29–02 h 31 | execution et nonfunctional, preuves du paquet et mesures | Avis favorables. Réserve sur la mesure inter-jobs levée par les quatre intervalles de cluster.log 534, distincts des trois paquets. |
| 4, 02 h 30–02 h 31 | navigation et accessibilite, vérification des traces réelles | B10 vérifié sur l’état modifié à 320 px. Limites dans la rubrique UI. |
| 5 | Aucune mission | Audit sans correction. |
| 6, 02 h 31–02 h 33 | governance, revue des mandats | Aucun dépassement établi. Séparation des auteurs et lecteurs, mandat distinct du cycle 003. Réserve mineure sur la traçabilité des appels externes, des coûts et des durées individuelles. |
| 6, 02 h 31–02 h 33 | trace, matrice et historique | Favorable avec réserves. Empreintes applicatives, qualité, rapport UI et codes vérifiés. Distinction des inventaires globaux et ciblés intégrée. |
| 6, 02 h 33–02 h 34 | synthese, décision indépendante | GO avec réserves locales, confirmé par le coordinateur. Aucune erreur bloquante selon errors-v1. Avant livraison, contrôler les trois fichiers CI nouveaux, réconcilier le workflow et renouveler les preuves sur la révision finale. |

Les registres ont été contrôlés par python -B tools/workflow.py --missions avant lancement par lot de 2, 9 puis 16 déclarations cumulées. Un encodage de tableau imbriqué refusé lors de la préparation du deuxième lot a été rectifié avant toute mission du lot. Nouvelle vérification avant synthèse des 24 déclarations du cycle et des 16 de l’audit, codes 0. git diff --check HEAD code 0 et index Git vide. Aucune délégation de correction. Les contrôles du registre vérifient les déclarations, sans garantir l’isolation du client.

## Correspondance des tâches et contrôle final

qa_planification, v703-planification, vers 02 h 34–02 h 36. Registre étendu et validé avant lancement. Le contrôle initial indique M02 sans attribution, prochain numéro 008. Seule création, tâche 008, P3 facultative, sans dépendance, responsable story_realisation, relecteur qa_regression. Première tâche disponible pour un futur mandat. Aucune réutilisation, aucun changement des tâches terminées, aucune correction lancée. Aucun exemple HTTP nécessaire.

Reprise ciblée sur demande uniquement, `$validation-workflow-fr story 070 avec corrections fiche docs/stories/070/validation/2026-12-29-0221-9a7b13e/M02.md`.

Contrôle final depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/070/validation/2026-12-29-0221-9a7b13e/index.md --strict` code 0, M02 vers 008. Registres du cycle et de l’audit, `python -B tools/workflow.py --story 070` et `git diff --check HEAD` codes 0. Le rappel sur la cartographie NFR historique est traité par la matrice ci-dessus. La décision d’intégration appartient à l’équipe.

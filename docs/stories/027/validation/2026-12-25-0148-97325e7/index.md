# Story 027 - Validation du 25 décembre 2026 - NO GO

[Story](../../story.md) · [Plan figé](../../cycles/002/plan.json) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Reçu 002](../../cycles/002/task-002.md) · [Reçu 003 et mesures](../../cycles/002/task-003.md) · [Suivi](../../cycles/002/suivi.md) · [Registre](../../cycles/002/missions.json) · [Audit précédent](../2026-12-24-2228-97325e7/index.md)

La perte d'agent laisse un verdict BLOCKED correct mais fait échouer la lecture du motif attendu. La reprise reste partiellement vérifiée. Les sondes du paquet et des frontières avancent sans établir la qualification finale. Les diagnostics sont en attente et l'écart de mandat i3 interdit à lui seul un GO. Suspendre toute promotion et toute nouvelle exécution automatique.

## Périmètre

Audit unique sans correction dans `.worktrees/027`, branche `story/027-evidence`. Base demandée, ancêtre commun et HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. `git diff` et `git diff 97325e7` concordent sur 17 fichiers ci/ et docs/guides/workflow.md (+1969, -169). Aucun renommage ni suppression observé. Empreinte du diff binaire de ces chemins transmis par PowerShell à git hash-object --stdin, `858786d4fc3a96c641ff4b74583fa53799d07e36`.

- ci/source.py:37-46, registry.py:32-42,85-104, client.py:11-15 et jenkins/init.groovy:74 ajoutent la cible à l'admission et migrent SQLite v4 vers v5. Drainer et sauvegarder avant mise à niveau coordonnée.
- ci/jenkins/Jenkinsfile:22-75, broker.py:45-63, snapshot.py:150-189 et evidence.py:530-580 organisent les deux passages, la réutilisation et la reprise sous protocole 027. isolation.py:232-234 et runner/probe.py intègrent le navigateur. Six fichiers de tests, ci/README.md et le guide accompagnent ces changements.
- Sept ajouts non suivis indispensables, contrôlés par git hash-object, préfixes des empreintes ci-dessous. Autres ajouts sous docs/stories/027 réservés aux décisions, tâches, cycles et preuves. Aucun changement étranger identifié. Aucune modification du client web, des droits ou du contrat REST. Aucun exemple HTTP nécessaire.

| Chemin sous ci/ | Empreinte courte | Usage |
|---|---|---|
| promotion.py | 275ca111 | Décision terminale |
| review.py | 4ca2e3d2 | Comparaison |
| qualify_probe.py | 165d7427 | Qualification isolée |
| runner/browser.config.cjs | 97a4dbac | Configuration Playwright |
| runner/browser.py | 59cf68db | Contrôles sur le paquet |
| runner/release.test.ts | 29247829 | Parcours complémentaires |
| runner/reporter.cjs | 9665a62f | Restitution expurgée |

## Critères et couverture

Les références de tests désignent des assertions inspectées. Seuls les résultats du reçu 003 caractérisent la dernière campagne. Les simulations isolent les refus, sans attester une promotion réelle.

| Critère | Risque et résultat attendu | Preuve et limite sous ci/ |
|---|---|---|
| C1 | Échanger un rapport vert entre builds doit bloquer même après recalcul | promotion.py:52-66 et test_broker.py:1306,1704 contrôlent l'identité. Aucun verdict favorable réel documenté avec revue indépendante. |
| C2 | Figer source et cible, tracer les parents, bloquer conflit ou incompatibilité | snapshot.py:151-176, evidence.py:638-658 et test_broker.py:494,506,723. Trois refus réels sur combinaison dans le reçu 003. |
| C3 | Refuser paquet différent, parcours absent ou dépassement | runner/browser.py:118-137, promotion.py:125-134 et test_runner.py:132,153. Deux séries positives, revue manuelle et mesures incomplètes. |
| C4 | Détecter rapport remplacé, durée incohérente ou référence déplacée | evidence.py:358-406, promotion.py:69-100,146-155, test_broker.py:752,1306. La lecture historique ne qualifie pas les pointes actuelles. |
| C5 | Relire échec et correction à 80 et 120 colonnes, refuser une exemption abusive | evidence.py:624-661, test_broker.py:390,1327,1862. Échec de test_build.py:498 sur perte d'agent. |
| C6 | Refuser cycle, dépendance interdite, accès direct et inspection obsolète | promotion.py:34-49,69-91 et test_broker.py:1797,1862. Frontières exercées, inspections incomplètes. |
| C7 | Sans hook ni SonarQube, refuser une alerte faible nouvelle ou aggravée et tolérer un déplacement seul | review.py:110-148, test_broker.py:1818-1860. Exports synthétiques, couverture réelle à établir. |

## Commandes et mesures

Depuis la racine imposée, [campagne du coordinateur](../../cycles/002/task-003.md) réutilisée sur mandat, sans relance Docker ni suite dans cet audit. Python 3.13.7, JDK 25, Gradle 9.9.4, PostgreSQL et Jenkins jetables. SHA combiné synthétique `b40b161a1029fc296820848dbe08fa9ad2b66a18`, parents cible `441f11d1db373942aaa1c20f9d0e4de188b7816a` et source `131372b132b4ef3773c4ecf6bb5f1ae03c80df2d`. La sonde de confiance locale exercée sur des dérivés de la base ne prouve pas une livraison du travail local. Image et détails par phase dans le reçu.

| Commande | Code | Observation |
|---|---|---|
| `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` | 1 | 123 tests en 2035,560 s, un échec test_lost_agent. Nombre d'ignorés et cache non attestés. |
| `python -B -m unittest ci.test_cluster` | 0 | 3 tests en 141,055 s |
| `python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --copies 2` | 0 | Deux copies froides, décision BLOCKED attendue faute de revue |
| Même commande avec `--boundaries` à la place de `--copies 2` | 0 | Essai isolé de 01 h 28, sources acceptées puis trois refus attendus. Mesure concurrente antérieure écartée. |
| `python -B tools/workflow.py` et `git diff --check` | 0 | Vérifications du coordinateur. Notifications Git LF/CRLF hors diagnostics produit. |

| Seuil | Résultat par tentative | État |
|---|---|---|
| N1 | Deux copies avec zéro ressource résiduelle et zéro marqueur divulgué. Le test de perte d'agent s'arrête avant le contrôle de propreté, du parent et du succès du rejeu. | Échec requis, pas de faux succès observé |
| N2 | Cycle 28471 ms, dépendance interdite 46355 ms, accès direct 29043 ms. Échecs combinés quick, quick et java respectivement. | Trois refus sur quatre en conditions réelles. Alerte faible et déplacement simulés. |
| N3 | Deux fois 47 cas et 14 contrôles axe sur le paquet, 51752 et 47860 ms. | Automatisation favorable, contrôles humains incomplets |
| N4 | En ms, admissions 105, 106, 67 (<60000), vérification 101, 51, 54. Durées Jenkins 246429, 123563, 117575 (<1800000). Pic deux, un par branche. Sur les copies avec navigateur, 362537 et 359990 (écart 2547), admissions 73 et 35, collecte 83 et 73. | Seuils observés séparément. Série concurrente sans navigateur. Cumul après perte d'agent et saturation non attestés. |

Budgets du protocole par runner de 4 CPU, 8 Gio et 10 Gio temporaires. Revoir les mesures brutes, les limites effectivement appliquées et les signaux de saturation avant toute attestation.

## UI sur le paquet combiné

Chromium isolé, Playwright 1.66.1, axe 4.14.1. Les deux avis UI rapprochent le [reçu 003](../../cycles/002/task-003.md) de l'inventaire figé dans ci/runner/browser.py:13-70,118-137. Deux fois 47 succès (3 accessibilité, 26 UI, 10 workflow, 8 release), 14 contrôles axe par copie, zéro violation, analyse incomplète ou trace manquante. Les empreintes de paquet rapportées sont `a6aedca09c2be15b782c663d2ffa084a5a3f18078c463d577474ee4d812de382` et `06a512b5c964a8e066aedd026dfd666e03e87caa8fa7d55ead8c75c364364803`. Le profil exige zéro violation, seuil plus strict que zéro nouvelle violation.

| Écran, état et saisie | Étapes et attendu | Observé et limites |
|---|---|---|
| Projets, édition, pointeur et clavier à 1280 et 390 px | Sélectionner A, annuler, simuler un 503, vérifier le brouillon, reprendre, double clic au pointeur. Une écriture, statut et retour du focus | Succès sur synthèse, ci/runner/release.test.ts:45-117. PATCH retardé. Focus intermittent en exploration, à surveiller sans délai. Erreur HTTP simulée, aucune panne serveur attestée. |
| Actions, conflit et liaison, clavier et pointeur, y compris 320 px | Conserver le brouillon, choisir la version, lier à B, revenir à A puis actualiser et resélectionner | Succès sur synthèse, release.test.ts:118-162. Persistance des données après resélection, restauration automatique non démontrée. PostgreSQL jetable, listes vides simulées distinctes des données persistées. |
| Navigation et restitution, 320 px et 640 px à échelle 2 | Tab, Maj+Tab, Entrée, Échap et flèches. Examiner cibles sans survol, débordement, ordre et visibilité du focus, contraste et annonces après erreur | Assertions automatisées favorables. Le focus forcé dans web/tests/e2e/accessibility.test.ts:24,36 limite la preuve initiale. Vérification humaine bloquée, gravité majeure. L'échelle 2 ne démontre pas le zoom natif à 200 %. |

Aucun changement visuel produit. La commande web/scripts/validate-ui.ps1 reconstruit localement et ne qualifie pas ce paquet. Sur mandat, aucun nouveau navigateur ni Docker, aucune suite relancée. Le reçu décrit les compteurs expurgés du profil CI. Aucune trace brute consultée, ni results.json ou html/index.html communiqués. Contrôler au lecteur d'écran, vérifier l'absence de masquage du focus et l'état juste après erreur avant toute tabulation. Aucun écart WCAG confirmé, aucune certification.

## Conception, compatibilité et supervision

- SRP, ISP et DIP. Les décisions de promotion orchestrent Git, Jenkins et les fichiers dans ci/promotion.py:100-154. La comparaison de ci/review.py:110-148 prend des données sans dépendre de Jenkins. Les consommateurs disposent de fonctions ciblées.
- LSP. ci/test_broker.py:1877-1891 couvre la consultation v1/v2 et le refus de promotion. Un historique 026 interrompu avant le premier manifeste reste à caractériser lors de la migration (B06). ci/registry.py:35-39,93-103 suit la nouvelle clé de [conception](../../conception.md) incluant la cible. Aligner l'ADR 002:15 à la livraison.
- OCP, DRY et KISS. ci/jenkins/Jenkinsfile:22-25 répète deux fois les six étapes de ci/runner/probe.py:12. Dériver la seconde liste et tester la concordance limiterait le risque d'oubli. Rapprocher les motifs de ci/evidence.py:38-40,160 et ci/promotion.py:88-90 lors d'une évolution. Améliorations facultatives. Aucune abstraction spéculative relevée pour YAGNI.
- Confidentialité. Identité Jenkins, pointes Git et revue approuvée contrôlées dans ci/promotion.py:52-66,94-155 et ci/review.py:151-159. Vérifier humainement le canal indépendant d'approbation. La sonde de qualification relit et affiche un rapport complet en échec hors navigateur (ci/qualify_probe.py:145-166). Caractériser le risque R02 sans supposer de fuite réelle.
- Charge. ci/broker.py:178 et ci/client.py:106-133 réconcilient les tentatives à chaque étape. Estimation de 1 + J GET pour J jobs, O(JB+Q) en mémoire pour B builds par job et Q en file. Surveiller délai maximal depuis modification Git, mémoire et erreurs Jenkins par tentative sans jetons. ci/promotion.py:132 ne mesure que depuis l'insertion SQLite. Conserver la mesure indépendante depuis le changement Git de ci/test_build.py:899-904,954-960 et l'attestation de ci/review.py:126-132.

## Diagnostics statiques

Politique `regressions-v1` du cycle 002. Référence 97325e7 et même HEAD avec travail local. Les documents hors Git affectent le snapshot. Relever les empreintes après stabilisation avant toute collecte probante. Les sorties de préparation du [suivi](../../cycles/002/suivi.md) précèdent les dernières modifications de CI. Java et web applicatifs inchangés. Leurs mesures ne couvrent pas les nouveaux scripts.

Les compteurs indiquent erreurs / avertissements / faibles. Classes dans l'ordre new / worsened / unchanged / improved / resolved. Chaque ? indique une valeur inconnue et interdit de conclure à zéro régression. Versions attendues par ci/review.py:16 à distinguer des versions observées.

| Outil, méthode et périmètre | Code référence / local | Compteurs référence → local | Classes | Statut |
|---|---|---|---|---|
| JDK 25.0.5.1, Gradle 9.9.4 hors ligne, compileJava et compileTestJava sans cache avec --rerun-tasks | 0 / 0 | 0/?/? → 0/?/? | ?/?/?/?/? | 19 tâches par côté en 38 et 41 s avec Checkstyle. Avis du lanceur natif des deux côtés, première tentative PowerShell interrompue, comparaison en attente. |
| Checkstyle 10.26.1 attendu, checkstyleMain et checkstyleTest | 0 / 0 | 0/0/0 → 0/0/0 dans les XML lus | ?/?/?/?/? | Quatre XML sans entrée par côté selon suivi, tests sans source dans les modules, preuve normalisée absente |
| TypeScript 5.9.3 attendu, npm ci --offline puis npm run check sous web/ | 0 / 0 | 0/?/? → 0/?/? | ?/?/?/?/? | Comparaison en attente |
| ESLint 10.17.0 attendu, npm run lint sous web/, 27 fichiers | 0 / 0 | 0/?/? → 0/?/? | ?/?/?/?/? | Seuil nul, comparaison en attente |
| JetBrains IU-263.9005.84 Project Default, inspect.bat -d ci -v2 sur copies et caches isolés | 0 / 0 | 14/27/95 → 24/45/181 et une autre sévérité | ?/?/?/?/? | 37 puis 44 analyses terminées, revue obligatoire |

Coordinateur, 01 h 38–40, exports temporaires `iac027-audit-88a40ac640234a5984a5bc21b8f50022`. Les fichiers CI modifiés et ajoutés concordent avec la copie. Profil local Project Default SHA-256 `592FA944950D89BF356CE9DF767FF8F9904F1E8289EF9FC641016CCFB9EFC931`. SDK temurin-25 seul configuré, activation effective, plugins et couverture indirecte complète non attestés. Ajouter à la revue la sévérité inconnue GRAMMAR_ERROR, GrazieInspection ci/runner/release.test.ts:81. Les totaux antérieurs du suivi sont périmés. Aucune soustraction des totaux ne permet de classer un diagnostic.

Pas de paires réelles normalisées complètes pour exécuter validation_summary.py. État pending après revue et nouvelle collecte. D01 limite la reprise à la collecte ou à la revue, aucun diagnostic transformé en correction.

Python 3.13.7 `-B -W always`, compile() en mémoire par qa_statique sur les 18 fichiers Python ajoutés ou modifiés, code 0, zéro erreur ou alerte observée, comparaison par classe inconnue. Revue des lignes ajoutées de code, commentaires et tests en anglais sans écart signalé. Aucun commit. Le périmètre TypeScript web (web/tsconfig.json:28) ne couvre pas ci/runner/release.test.ts.

À 01 h 46 avant édition du dossier, `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot`, code 0. Empreinte de référence `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347`. Travail local `097448c1c837362572c364283a7a2bc889c6f78431f62fbe5c83b36ff4e069b8`. Ces valeurs ne sont pas attribuées rétroactivement aux exports du prévol ni aux copies IDE.

## Reçu des missions

Cycle 002, 25 décembre, heure locale. Mandat v2 sur la révision indiquée, critères C1-C7 et N1-N4. Identifiants du registre v2- suivis du rôle sans qa_, v2b- pour la reprise des deux spécialistes UI. Contextes vierges distincts hormis ces reprises prévues. Au plus deux agents actifs en plus de v2. Coûts et modèles individuels non exposés. Périodes arrondies englobant les lots.

| Période | Rôles qa_ | Mandat et résultat |
|---|---|---|
| 01 h 38–40 | perimetre, metier | Git et lecture, carte et critères |
| 01 h 40–43 | regression, architecture, robustesse, securite, performance, navigation, accessibilite | Revue du code, contrats et tests. R01, B06, R02 et préparation UI |
| 01 h 43–44 | couverture | Assertions manquantes sur la reprise, la migration et l'UI |
| 01 h 44–46 | statique, execution, nonfunctional, navigation et accessibilite en reprise | Git, Python en mémoire et reçus. N1 en échec, N2 et N4 partiels, N3 automatisé favorable |
| 01 h 46–01 h 48 | trace, governance, synthese | Lecture croisée, Git et avis ci-dessous |

Aucune correction. Le seul rédacteur de l'audit est v2, pour le registre et le dossier. Aucune modification produit des relecteurs observée. Le contrôle `python -B tools/workflow.py --missions docs/stories/027/cycles/002/missions.json` a détecté un défaut de structure puis, lors de la reprise UI, des identifiants en doublon. Les déclarations ont été rectifiées et validées avant les délégations correspondantes. Un registre ne prouve pas l'isolement effectif.

## Décision et rapprochement

- qa_trace recommande NO GO. L'audit 001 est le seul antécédent. Les 110 tests verts de 002 ne remplacent pas les 123 du dernier état dont un échoue. Le refus sans revue est réel, le chemin positif et l'autre build reposent sur simulations.
- qa_governance confirme NO GO obligatoire. [G01](G01.md) décrit le lancement d'un cluster concurrent par i3 malgré son mandat hors Docker. Mesures chevauchées invalidées, incident circonscrit selon le suivi. Auteurs et relecteurs distincts. Aucune exposition constatée. Coûts, concurrence et habilitations effectives ne sont pas prouvés par les déclarations seules. Intervention humaine hors tableau des travaux produit.
- qa_synthese confirme NO GO avec blocage externe, suite en échec, décision réelle incomplète et comparaisons indisponibles. L'audit retient ce verdict. Les améliorations DRY sont facultatives et la sortie brute R02 reste un risque sans exposition démontrée.

[B01](../2026-12-24-2228-97325e7/B01.md) et [B02](../2026-12-24-2228-97325e7/B02.md) clos selon le reçu 002. Deux reprises BLOCKED sans résidu en 27,843 et 7,264 ms, 41 370 comparaisons du prédicat et trois tests cluster verts reconfirmés après 003. Aucune récidive établie. B06 concerne un historique 026 sans premier manifeste, situation distincte de la récupération 027.

B03, B04 et B05 passent de fonctionnalités manquantes à contrôles incomplets. R01 passe de P2 à P0 car l'expurgation du marqueur est démontrée mais le contrat de restitution fait échouer une suite obligatoire. B06 et R02 sont à confirmer avant modification. La revue humaine devra statuer sur la reprise 026, le canal de confiance de la revue, le zoom et les annonces, ainsi que l'isolation des agents. La reprise unique de 003 est consommée.

## Fiches ouvertes

- Blocage externe : oui
- Cause stable : ci.governance.docker-out-of-scope
- Cause stable : ci.broker.lost-agent-reason
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [R01](R01.md) | P0 | à corriger | story_realisation | Aucun | Préserver le diagnostic public après perte d'agent |
| [B03](B03.md) | P0 | contrôle bloqué | story_realisation | Aucun | Compléter la qualification humaine et les mesures du paquet |
| [B04](B04.md) | P0 | contrôle bloqué | story_realisation | Aucun | Prouver la comparaison sur la combinaison réelle |
| [B06](B06.md) | P1 | à confirmer | story_realisation | Aucun | Caractériser la reprise des archives 026 incomplètes |
| [R02](R02.md) | P1 | à confirmer | story_realisation | Aucun | Vérifier la confidentialité de la sortie de qualification |
| [B05](B05.md) | P0 | contrôle bloqué | story_realisation | [R01](R01.md), [B03](B03.md), [B04](B04.md), [B06](B06.md), [R02](R02.md) | Attester la décision du même build après revue |
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | [B05](B05.md) | Collecter les comparaisons complètes de la révision stabilisée |

## Conversion et reprise

Le premier contrôle a détecté B06 et R02 sans attribution et la dépendance de B05 envers B06. Ces scénarios précisent deux obligations déjà confiées à 003, la migration des historiques et l'expurgation des motifs. Aucun doublon créé.

| Numéro | Fiches | Dépendance et attribution |
|---|---|---|
| 003 réemployée | R01, B03, B04, B06, R02 puis B05 | Après 002 terminée, story_realisation et relecture qa_nonfunctional |
| 004 réemployée | D01 | Après 003, fix_outillage et relecture qa_statique, collecte ou revue uniquement |

003 est la première tâche selon les dépendances. 004 reste suspendue. La décision humaine G01 demeure distincte. Aucune exécution de tâche ni correction pendant l'audit. Aucun changement de code, test, référence visuelle ou historique. Le blocage externe reste actif. La commande de reprise ciblée, seulement après levée des blocages et mandat explicite, est `$validation-workflow-fr story 027 base 97325e7 avec corrections fiche docs/stories/027/validation/2026-12-25-0148-97325e7/R01.md`.

De 01 h 48 à 01 h 51, v2-planification a modifié uniquement les prompts 003 et 004. Après rectification du lien au guide CI, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/027/validation/2026-12-25-0148-97325e7/index.md --strict` et `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` retournent 0. Ordre 003 puis 004, prochain numéro libre 005. Le registre est valide. Les dépendances, profils et liens ont été revus.

Mission v2 de 01 h 38 à 01 h 51. Git en lecture, index vide et mêmes empreintes produit relevées en clôture. Les deux tâches terminées et l'édition précédente restent intactes. Aucune publication.

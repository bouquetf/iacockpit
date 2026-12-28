# Validation de la story 028 UI — NO GO

27 décembre 2026 à 14 h 18 CET. Le test Jenkins confirme les limites de concurrence. La bascule automatique du paquet Jenkins qualifié vers TEST reste sans preuve. La tâche 005 requiert une décision sur le raccordement au reçu de confiance #027.

- Cause stable : test.jenkins.automatic-handoff-unverified
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P1 | contrôle bloqué | story_realisation | 003 et 004 terminées | Relier la preuve indépendante au déploiement réel |

## Périmètre et gouvernance

Audit de la [story](../../story.md) entière, [conception](../../conception.md), [plan 002](../../cycles/002/plan.json), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [CI locale](../../../../specification/ci-cd-locale.md) et [exigences](../../../../specification/exigences-non-fonctionnelles.md). Dans .worktrees/028, branche story/028, HEAD, base et merge-base 0745fbc9305d2218b3541423e60d4cad73174a65. git status --short --untracked-files=all, git diff --cached vide, git diff et git diff 0745fbc. Cinq fichiers suivis de ci (+72/−14). README, CLI, evidence, service, test_broker. Neuf nouveaux fichiers ci pour journal, runtime, dashboard, proxy, sondes et tests, deux classes TestDeployment et TestDeploymentTest, documents de story et audits non suivis. Aucun changement étranger constaté.

Les 17 empreintes de build/wave2/review.json concordent. Sur 1 101 entrées de build/demande.json du [cycle précédent](../2026-12-27-1333-7fba426/index.md), seuls ci/deployment_runtime.py, ci/test_deployment_runtime.py et .iaflow/workflow.lock diffèrent. Entre 7fba426 et 0745fbc seul le verrou change. Réemploi limité aux entrées inchangées. Les rapports ajoutés modifient ensuite l’empreinte documentaire.

Avis gouvernance. [Missions](../../cycles/002/missions.json) et [suivi](../../cycles/002/suivi.md) cohérents, auteurs a3–a5 distincts des relecteurs r3–r5. v2 en contexte neuf, 25 min maximum. Capacité de quatre agents consommée par le parent et les audits. Passes locales selon les TOML, sans indépendance entre passes. V1 périmètre et métier, V2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, V3 couverture, V4 statique, exécution, non fonctionnel et deux contrôles UI, V5 exclue en audit, V6 traçabilité, gouvernance et synthèse, puis planification. Aucune correction, relance Docker, publication ou écriture Git dans cet audit. Coût non exposé. Une décision humaine distincte reste requise. Aucune reprise de 002, déjà épuisée.

## Critères, risques et couverture

Les chemins courts de preuves ci-dessous partent de build/wave2. D désigne probe4.log, S a4-final.log et J jenkins.log.

| Critère et tâches | Attendu | Observation et preuve |
|---|---|---|
| C1 002 | TEST, SHA et rapports, sans fusion ni mise à jour personnelle | D et ci/probe_dashboard.cjs, deux parcours avec sentinelles. TestDeployment.java:13–41 conditionné par les variables TEST. Aucun chemin de fusion. |
| C2 002 004 005 | Jenkins déclenche hors CI | D, réseau et base privés, proxy dédié. B02 levé. Le contrôleur arrêté est un témoin sans réseau. Producteur réel bloqué B03. |
| C3 001 002 005 | Succès complet automatique, refus incomplet | S, ci/test_deployment.py:55–77, promotion explicite et runtime simulé. ci/evidence.py:693–700 inscrit au PASS, ci/service.py:29–56 consomme. B03 pour le rapprochement réel prévu par la conception. |
| C4 002 003 004 | Accès local, données et ports distincts | D, 127.0.0.1 ports 56796 et 55436, sentinelles main et review, Host et Origin filtrés. B01 et B02 levés. |
| C5 002 003 | Santé, version et fumée avant bascule | D, trois refus et maintien des données et de la version saine, ci/probe_deployment.py:166–199. S, erreurs de commande et délai expurgés. |
| C6 001 002 005 | Refuser les retards, isoler les branches | D, tentative supplantée, instances coexistantes démarrées successivement. S, rejeu sérialisé. J, trois builds. Leur raccordement manque. |
| C7 001 002 005 | Empreinte du composant quarkus-app sans reconstruction | D, SHA-256 d196335a6d14cd43c3337a01430a67e1446f0a57dacd07671075111459f6b64e, troncature rejetée. S, manifeste altéré. Paquet local, identité avec Jenkins non prouvée. |
| C8 001 002 005 | Rejeu unique et SHA vérifié à la bascule | ci/deployment.py:97–115, transaction et tips. S, recheck_git et superseded_during_smoke. D, rejeu identique. Unicité de bout en bout bloquée. |

## Résolutions et traçabilité non fonctionnelle

[B01](../2026-12-27-1333-7fba426/B01.md) résolu par 003. a3-red.log code 1, a3-green.log code 0, puis S sur le candidat final. Le marqueur synthétique ne ressort ni dans les flux ni dans le journal ou la page. ci/deployment_runtime.py:29–36 supprime stderr et normalise les erreurs. Contrat de commande vérifié dans a3-contract.log.

[B02](../2026-12-27-1333-7fba426/B02.md) résolu par 004. a4-red-docker.log code 1, trois rôles héritaient des variables. a4-docker-final.log code 0, témoin positif et zéro rôle sur trois avec héritage, créations sans démarrage ni réseau, retrait par identifiant. ci/deployment_runtime.py:39–55 conserve la découverte du moteur local puis isole la configuration. Aucune valeur personnelle testée. Les empreintes après 003 correspondent aux entrées de 004, celles après 004 à review.json. Voir a3-summary.json et a4-summary.json.

| Exigences | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C1 002 | Clavier, focus et noms accessibles vérifiés dans D et les parcours ci-dessous. |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1 C5 002 | Refus textuel, contraste normal supérieur à 4,5 et axe sans violation observée. Limites ci-dessous. |
| NFR-E-001 NFR-E-007 | C1 002 | Suivi bureau et tests automatisés, screens-live.log et D. |
| NFR-S-002 NFR-S-004 NFR-S-006 | C2 C4 C5 001–005 | Confidentialité, corrélation des tentatives et séparation sur données synthétiques, S, D et résolutions ci-dessus. Reçu privé de bout en bout restant B03. |
| NFR-R-001 NFR-R-002 NFR-R-003 | C5 C6 C8 001 002 005 | S, interruption, reprise, rejeu sérialisé et succès tardif. J, reprise de l’observateur. B03 pour la bascule après cette reprise. |
| NFR-R-004 NFR-R-005 | C5 001 002 003 | S, failed_checks et nouvelle tentative après refus explicite. D, conservation et libération vérifiées. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–C8 001–004 | Comparaison, conception, verifyModules et régressions rouge puis vert B01/B02. |
| NFR-C-002 NFR-C-003 | C2 C6 001 002 005 | J, pic 1 sur main et review, 2 global. Limites respectées sur trois intervalles réels. |
| NFR-C-006 NFR-C-007 NFR-C-008 | C1 C3 C7 001 002 005 | SHA, parents, refus des substitutions et rapports hors ligne dans S et D. B03 pour relier ces preuves au build producteur. |
| NFR-C-010 NFR-C-011 | C2 C4 C6 001 002 004 005 | D, isolation et inventaires de préfixe vides avant et après. J, retrait du cluster. Inventaire de la chaîne commune encore absent. |

Règles de processus NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008 et NFR-W-009 prises en compte. Pas de nouveau formulaire, de modification des droits projet, du contrat OpenAPI ou de la passerelle. Pas de nouvelle obligation tirée des objectifs de délai, du zoom ou des tâches d’exploitation de #029.

## Conception et diagnostics

SOLID. Le journal dépend des cinq opérations du protocole Runtime, substituées dans les tests. Les commandes Docker sont isolées du métier. DRY. promotion.decision centralise le verdict, répétition nécessaire au moment de publier. KISS. Index unique ACTIVE et état STARTING sous verrou par branche. YAGNI. Seul quarkus-app est livré. La conception prévoit un rapprochement absent du watcher, voir B03. Pas de cycle Java observé. Compatibilité sans configuration TEST couverte par S. Code, commentaires et tests en anglais, guide technique en français. Historique intégral relu par dashboard.render, paquet en mémoire borné à 128 Mio et traitement séquentiel des branches. Surveiller latence, mémoire, refus et nettoyages. Mesures à froid et à chaud exploratoires non réalisées, sans charge sur service partagé.

Politique errors-v1. Ancienne synthèse 7fba426 sur le worktree changé refusée, code 2, quatre pending, jeton ea8b9dabeb23b3b475465d676fa6266e9939c400d2682f6266bcd6de5db61497. Nouvelle collecte indépendante pour 0745fbc. Sources de référence réutilisées sous build/a028/base après comparaison des entrées Java, web, Gradle et configuration à Git, fins de ligne normalisées. Le verrou de workflow distinct ne participe pas à ces contrôles. Empreinte de référence 4f3b0bad52d583979c7b80eae70ab30255b73783f898cefbbe9a7023ac3ea45a et du candidat avant rapports bf67a55361cf4654907b65568ca4904d63777c41562b550acc9dba380ad28b05.

Depuis la racine, python -B tools/validation_summary.py --target 0745fbc9305d2218b3541423e60d4cad73174a65 --policy errors-v1 avec --reports build/wave2/v2-{outil}-reference.json build/wave2/v2-{outil}-candidate.json dans l’ordre du tableau. v2-summary.json code 0, pass, continue, quatre appels, zéro pending, aucune promotion. Rapports normalisés après vérification des profils et des sorties actuelles en conservant les alertes antérieures sur sources inchangées. Aucun worsened, unchanged, improved ou resolved. Seuls les 28 avertissements javac sont new.

| Outil et profil | Méthode et preuve | Code référence/candidat | Erreurs et avertissements |
|---|---|---|---|
| javac Temurin 25.0.5.1, Gradle 9.9.4 build.gradle.kts | .\gradlew.bat --offline compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all, v2-*-gradle-ok.log | 0/0 après refus du verrou de cache 1/1 | Compilation à jour, 0 erreur. 0/28 avertissements classfile Vert.x 4.5.36 rattachés à TestDeployment, build/runtime-gradle-2.log. Avertissement natif externe du lanceur Gradle. |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml | même commande, quatre XML par côté, 68 puis 70 fichiers | 0/0 | aucune erreur ni alerte |
| TypeScript 5.9.3 web/tsconfig.json | npm.cmd --prefix web run check, v2-*-check.log | 0/0 | aucune erreur ni alerte |
| ESLint 10.17.0 web/eslint.config.js | npm.cmd --prefix web run lint, v2-*-lint.log | 0/0 | aucune erreur ni alerte |
| JetBrains Project Default | recommandé, non mesuré | inconnu | inconnus, faibles compris |

## Exécution et UI

- Python 3.13.7, python -B -m unittest ci.test_deployment_runtime ci.test_deployment ci.test_broker, code 0, 100 tests après 003 puis 101 après 004 en 93,555 s sans omission. Node 24.22.1, node --test ci/proxy.test.cjs, code 0, 3/3 après refus initial de création de processus. Voir a4-node-green.log et S.
- .\gradlew.bat quarkusBuild, package4.log, succès en 11 s, deux tâches exécutées sur 17. python -B -m ci.probe_deployment, D, 1 OK en 79,539 s. Codes numériques non inscrits dans ces deux journaux. Les lignes RemoteException de PowerShell encadrent la sortie native, sans échec unittest.
- Exécution du coordinateur via build/wave2/lanes.py avec sous-réseaux dédiés, ci.test_build.BuildTests.test_targeted_builds_after_observer_restart, J, 1 OK en 419,207 s. python -B build/wave2/a5-intervals.py code 0. Intervalles semi-ouverts en ms, main [1798377019085,1798377412353), review [1798377008516,1798377194991) et [1798377195397,1798377402682). python -B -m build.wave2.a5-check code 0, confirme le constat B03.
- Réemploi documenté dans l’index précédent, codes 0. .\gradlew.bat build --continue --warning-mode all, build/a028-full.log, 18 XML revus, 141 tests sans échec ni omission. npm.cmd --prefix web test, build/a028-vitest.log, 80/80. Suites auxiliaires Python MonitorTest, runner, contrôles et mesures, build/a028-extra-granted.log 58/58. Aucun contrat régénéré.
- Navigation vérifiée. Chromium sur pile isolée inchangée, powershell.exe -NoProfile -File build/a028/validate-ui.ps1, code 0. build/validation/iac-ui-5306c5d2ba3f/results.json revu, 44 attendus sans omission, échec ou instabilité. Rapport HTML et traces du premier audit. Éditions et persistance réelles, état vide simulé. Six pièces axe sans violation ou indéterminé selon cette revue.
- Suivi bureau et étroit. node build/a028/screens.cjs, code 0 antérieur, Chromium 161.0.8219.4, Playwright 1.66.1, axe 4.14.1, 1280 et 390 × 844. Rendu du dashboard sur données simulées, vide, attente, refus et actif. Tab, focus 3 px, clic pour les rapports, Health check failed visible puis retour All attempts au clavier. 14 analyses sans violation ni indéterminé, build/a028/screens-live.log.
- Accessibilité vérifiée sur deux instances de D, Chromium 320 × 800. Tab puis Entrée sur Reports for attempt et Open TEST, focus attendu observé, Build PASS, bandeau TEST, SHA et sentinelle propre à chaque branche. Aucun débordement ni violation axe, résultats incomplets non exportés par ci/probe_dashboard.cjs. Contrastes estimés sur blanc de 18:1 pour #161616 et 9:1 pour #003dab. Zoom natif et lecteur d’écran non évalués. Aucun obstacle essentiel observé sur ces parcours. La lecture après arrêt du vrai producteur reste bloquée en P1.

## Synthèse et conversion

Un seul blocage récurrent, B03. Les deux chaînes vérifiées séparément ne démontrent pas le transfert du paquet. Demander au responsable du service comment présenter automatiquement la preuve indépendante à la promotion puis faire contrôler la chaîne complète par qa_robustesse. Aucun accord de livraison. B01 → 003 et B02 → 004 terminées. B03 → 005 réutilisée avec ses deux dépendances satisfaites, aucune création. Première tâche corrective par dépendances 005, suspendue à la décision distincte. La tâche 002 reste ouverte. Aucune boucle.

Commande indicative après décision et mandat distinct uniquement

    $validation-workflow-fr story 028 UI base 0745fbc avec corrections fiche docs/stories/028/validation/2026-12-27-1418-0745fbc/B03.md

Contrôle final. controle.py puis controle.py --strict retournent 0, B03 → 005, ordre 005, prochain numéro 006. tools/workflow.py --missions et --story 028 retournent 0. Avertissement de story historique sans correspondance NFR automatique compensé par la matrice. git diff --check propre, état produit inchangé.

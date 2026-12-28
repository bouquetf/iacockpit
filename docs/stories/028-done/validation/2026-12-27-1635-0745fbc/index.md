# Validation de la story 028 UI — NO GO

27 décembre 2026 à 16 h 35 CET. Le raccordement de la revue indépendante est implémenté et testé. La preuve que le paquet produit par Jenkins devient automatiquement l’instance TEST manque toujours. Les trois archives observées ont des empreintes différentes de celle de la sonde.

- Cause stable : test.jenkins.automatic-handoff-unverified
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P1 | contrôle bloqué | story_realisation | 003 et 004 terminées | Qualifier le transfert du paquet approuvé sur la même chaîne |

## Cible et méthode

[Story](../../story.md), [conception](../../conception.md), [critères qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [cycle 003](../../cycles/003/plan.json), [spécification CI, étape 5](../../../../specification/ci-cd-locale.md) et [exigences](../../../../specification/exigences-non-fonctionnelles.md). Racine .worktrees/028, branche story/028, HEAD et merge-base de 0745fbc égaux à 0745fbc9305d2218b3541423e60d4cad73174a65. La conception mentionne encore 7fba426, évolution du seul verrou jusqu’à la base retenue selon [l’audit précédent](../2026-12-27-1418-0745fbc/index.md).

git status --short --untracked-files=all, git diff --cached vide, git diff et git diff 0745fbc. Cinq fichiers suivis sous ci (+105/−21), README, CLI, evidence, service, test_broker. Neuf nouveaux fichiers ci pour journal, runtime, dashboard, proxy, sondes et tests, deux classes TestDeployment et TestDeploymentTest et dossier documentaire 028 non suivis. Aucun changement étranger relevé. Les 16 empreintes de build/wave4/v.json concordent. Par rapport à build/wave2/v2.json, seuls ci/README.md, evidence.py, service.py, deployment.py et test_deployment.py ont changé. Réemploi limité aux entrées inchangées.

[Missions](../../cycles/003/missions.json) et [suivi](../../cycles/003/suivi.md). Avis g et t du parent conformes sur mandats, périmètre et empreintes avant fin de sonde. r6 favorable sur 006, r5 maintient B03 sur 005. Mission v en contexte neuf, quatre places partagées. Passes locales suivant les TOML, sans indépendance entre passes. V1 périmètre et métier, V2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, V3 couverture, V4 statique, exécution, non fonctionnel et deux revues UI. V5 exclue en audit. V6 rapprochement local des preuves et synthèse, avis complémentaires s et p coordonnés par le parent à consigner au suivi. Coût non exposé. Aucune correction, nouvelle boucle, publication ou modification Git.

## Couverture des critères obligatoires

Dans build/wave4, S désigne a6-final.log, J a5-jenkins.log et D a5-probe.log.

| Critère et tâches | Attendu | Observation et preuve |
|---|---|---|
| C1 002 | TEST, SHA et rapports, sans fusion ni mise à jour personnelle | D, deux sentinelles et liens. TestDeployment.java:13–41 conditionné par les variables TEST. Aucun chemin de fusion. |
| C2 002 004 005 006 | Jenkins déclenche hors CI | D, réseau et base privés. J, refus sans reçu. Déclenchement réel bloqué B03. |
| C3 001 005 006 | Succès complet automatique, refus incomplet | S, watcher avec reçu indépendant et reprise. ci/service.py:29–57 et ci/deployment.py:145–175 rapprochent les reçus. J, deux scans sans reçu et zéro déploiement. Aucun PASS indépendant réel. |
| C4 002 003 004 | Accès local et isolation | D, ports 57635 et 57671 sur 127.0.0.1, sentinelles distinctes, proxy dédié. |
| C5 002 003 | Santé, version et fumée avant bascule | D, trois refus et maintien de la version saine, ci/probe_deployment.py:166–199. S, erreurs et délais expurgés. |
| C6 001 002 005 006 | Refuser les retards, isoler les branches | D, tentative supplantée, instances coexistantes. S, accès concurrents. J, trois builds. B03 pour la bascule réelle. |
| C7 001 002 005 006 | Empreinte du composant quarkus-app sans reconstruction | D, SHA-256 d196335a6d14cd43c3337a01430a67e1446f0a57dacd07671075111459f6b64e et paquet incomplet rejeté. J, empreintes commençant par 0d3df268, 1b2a6785 et 7a69ce83, archive altérée refusée. Identité non démontrée. |
| C8 001 002 005 006 | Rejeu unique et SHA vérifié à la bascule | ci/deployment.py:178–193, transaction et tips. S, recheck_git et superseded_during_smoke. D, rejeu identique. Unicité de bout en bout bloquée. |

## Traçabilité non fonctionnelle

| Exigences | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C1 002 | Clavier, focus et noms accessibles vérifiés dans D. |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1 C5 002 | Refus textuel, contraste normal supérieur à 4,5 et axe sans violation observée. Limites ci-dessous. |
| NFR-E-001 NFR-E-007 | C1 002 | Suivi bureau et tests automatisés, screens-live.log et D. |
| NFR-S-002 NFR-S-004 NFR-S-006 | C2 C4 C5 001–006 | Confidentialité, corrélation des tentatives et séparation sur données synthétiques, S, D et J. Canal indépendant réel à qualifier. |
| NFR-R-001 NFR-R-002 NFR-R-003 | C5 C6 C8 001 002 005 006 | S, interruption, conflits de dépôts et rejeu concurrent. J, reprise de l’observateur. B03 pour la bascule après reprise. |
| NFR-R-004 NFR-R-005 | C5 001 002 003 006 | S, failed_checks et nouvelle tentative après refus explicite. D, conservation et libération vérifiées. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–C8 001–006 | Comparaison, conception, verifyModules et régressions B01/B02. a6-before.txt puis S pour le raccordement. |
| NFR-C-002 NFR-C-003 | C2 C6 001 002 005 006 | J, pic 1 sur main et review, 2 global. |
| NFR-C-006 NFR-C-007 NFR-C-008 | C1 C3 C7 001 002 005 006 | J, SHA, parents, trois manifestes relus hors ligne et refus de substitution. B03 pour relier ces preuves à l’instance après arrêt. |
| NFR-C-010 NFR-C-011 | C2 C4 C6 001 002 004 005 006 | D, isolation et inventaires vides avant et après. a5-post.log, zéro conteneur, réseau et volume sur trois préfixes. B03 pour la chaîne commune. |

NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008 et NFR-W-009 relèvent du processus. Aucun formulaire, droit projet, contrat OpenAPI ou accès passerelle modifié. Délais, zoom et mesures à froid et à chaud exploratoires, hors blocages.

## Conception et diagnostics

SOLID. Le journal dépend des cinq opérations injectables de Runtime. La validation de configuration importe ponctuellement le runtime Docker. DRY. promotion.decision centralise le verdict, recalculé avant activation. KISS. Unicité ACTIVE et passage de WAITING à QUEUED sous transaction. YAGNI. Seul quarkus-app est livré. Pas de cycle Java observé. Sans TEST la promotion reste utilisable. Code, commentaires et tests en anglais, guide technique en français. Historique intégral relu par dashboard.render, paquet en mémoire borné à 128 Mio et traitement séquentiel des branches. Surveiller latence, mémoire, refus et nettoyages.

Politique errors-v1. Paires v2 périmées, puis formats de couverture asymétriques, code 2 et quatre pending dans chaque cas. Nouvelle collecte candidat, reprise de la référence immuable et normalisation symétrique avec diagnostics.coverage. Les 28 avertissements antérieurs restent comptés sur les sources Java inchangées car la compilation est à jour. Référence 4f3b0bad52d583979c7b80eae70ab30255b73783f898cefbbe9a7023ac3ea45a et candidat avant rapports f29d287a921bf992c5660dbfedebd55021c0c79acbe9ca676e0bc6c032af0bb2. Toute écriture documentaire modifie ensuite l’empreinte globale.

python -B tools/validation_summary.py --target 0745fbc9305d2218b3541423e60d4cad73174a65 --policy errors-v1 avec --reports build/wave4/v-{outil}-reference.json build/wave4/v-{outil}-candidate.json dans l’ordre du tableau. v-complete.json code 0, pass, continue, quatre appels, zéro pending, aucune promotion. Seuls les 28 avertissements javac sont new. Autres classes à zéro.

| Outil et profil | Méthode et preuve | Code référence/candidat | Erreurs et avertissements |
|---|---|---|---|
| javac Temurin 25.0.5.1, Gradle 9.9.4 build.gradle.kts | .\gradlew.bat --offline compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all, build/wave2/v2-reference-gradle-ok.log et v-gradle-ok.log | 0/0 après refus du verrou de cache | 0 erreur. 0/28 avertissements classfile Vert.x 4.5.36 rattachés à TestDeployment, build/runtime-gradle-2.log. Avertissement natif externe du lanceur Gradle. |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml | même commande, quatre XML par côté, 68 puis 70 fichiers | 0/0 | aucune erreur ni alerte |
| TypeScript 5.9.3 web/tsconfig.json | npm.cmd --prefix web run check, v-check.log | 0/0 | aucune erreur ni alerte |
| ESLint 10.17.0 web/eslint.config.js | npm.cmd --prefix web run lint, v-lint.log | 0/0 | aucune erreur ni alerte |
| JetBrains Project Default | recommandé, non mesuré | inconnu | inconnus, faibles compris |

## Exécution et UI

- Python 3.13.7, python -B -m unittest ci.test_deployment ci.test_broker ci.test_deployment_runtime, code 0, 106 tests en 115,835 s sans omission. a6-summary.json, après refus temporaire WinError 5 puis quatre tests ciblés réussis. Node 24.22.1, node --test ci/proxy.test.cjs, code 0, 3/3 antérieurs sur proxy inchangé, build/wave2/a4-node-green.log.
- .\gradlew.bat quarkusBuild, a5-package.log, succès en 25 s, deux tâches exécutées sur 17. python -B -m ci.probe_deployment, D, 1 OK en 88,121 s. Codes numériques non inscrits dans ces deux journaux.
- python -B -m build.wave4.a5-live BuildTests.test_targeted_builds_after_observer_restart, J, code 0, 1 OK en 365,178 s. a5-intervals.log, intervalles semi-ouverts en ms, main [1798385346268,1798385691903), review [1798385346267,1798385545150) et [1798385545509,1798385692209). La sonde ajoute des observations et des sous-réseaux dédiés au test existant.
- Réemploi documenté dans l’index précédent, codes 0. .\gradlew.bat build --continue --warning-mode all, build/a028-full.log, 18 XML revus, 141 tests sans échec ni omission. npm.cmd --prefix web test, build/a028-vitest.log, 80/80. Suites auxiliaires Python MonitorTest, runner, contrôles et mesures, build/a028-extra-granted.log 58/58. Aucun contrat régénéré.
- Navigation vérifiée. Chromium sur pile isolée inchangée, powershell.exe -NoProfile -File build/a028/validate-ui.ps1, code 0. build/validation/iac-ui-5306c5d2ba3f/results.json revu, 44 attendus sans omission, échec ou instabilité. Rapport HTML et traces du premier audit. Éditions et persistance réelles, état vide simulé. Six pièces axe sans violation ou indéterminé selon cette revue.
- Suivi bureau et étroit. node build/a028/screens.cjs, code 0 antérieur, Chromium 161.0.8219.4, Playwright 1.66.1, axe 4.14.1, 1280 et 390 × 844. Rendu du dashboard sur données simulées, vide, attente, refus et actif. Tab, focus 3 px, clic pour les rapports, Health check failed visible puis retour All attempts au clavier. 14 analyses sans violation ni indéterminé, build/a028/screens-live.log.
- Accessibilité vérifiée sur deux instances de D, Chromium 320 × 800. Tab puis Entrée sur Reports for attempt et Open TEST, focus attendu observé, Build PASS, bandeau TEST, SHA et sentinelle propre à chaque branche. Aucun débordement ni violation axe, résultats incomplets non exportés par ci/probe_dashboard.cjs. Contrastes estimés sur blanc de 18:1 pour #161616 et 9:1 pour #003dab. Zoom natif et lecteur d’écran non évalués. Aucun obstacle essentiel observé sur ces parcours. La lecture après arrêt du vrai producteur reste bloquée en P1.

## Décision et conversion

[B01](../2026-12-27-1333-7fba426/B01.md) → 003 et [B02](../2026-12-27-1333-7fba426/B02.md) → 004 restent résolus selon les essais rouge puis vert du précédent audit et S sur runtime inchangé. B03 → 005 réutilisée, dépendances 003 et 004 satisfaites. 006 terminée apporte le raccordement. Aucune création. Première tâche corrective 005 suspendue à la fourniture d’une revue indépendante sur installation jetable. 002 reste ouverte. Ne pas déduire d’approbation du candidat. Aucune autorisation de livraison.

Reprise indicative uniquement après nouvelle preuve et mandat distinct

    $validation-workflow-fr story 028 UI base 0745fbc avec corrections fiche docs/stories/028/validation/2026-12-27-1635-0745fbc/B03.md

Avis finaux transmis par le parent. qa_synthese confirme B03 et qa_planification confirme le réemploi de 005 après 006. controle.py puis --strict, workflow.py --story 028 et --missions retournent 0. Ordre 005, prochain numéro 007. Avertissement de story historique sans correspondance NFR automatique compensé par la matrice. git diff --check propre.

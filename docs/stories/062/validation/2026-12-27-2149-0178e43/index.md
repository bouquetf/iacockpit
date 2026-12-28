# Validation de la story 062 — NO GO

Audit UI du 27 décembre 2026 à 21 h 49, cycle 001, tentative 1. La CI peut réactiver un essai d’une révision contredite par l’historique. Trois intégrations manquent. La qualification complète est bloquée. Aucune autorisation d’intégration.

- Cause stable : tracking.attempt.conflicting-revision
- Cause stable : tracking.history.grouped-closures
- Cause stable : tracking.qualification.missing-evidence

## Candidat et mandats

Racine ., branche story/062. HEAD, base et merge-base 0178e4379410b3e75679900dbd180ee581db6d3c. Premier audit, aucune résolution antérieure. Plan [errors-v1](../../cycles/001/plan.json). Lire [story](../../story.md), [conception](../../conception.md), [qualification](../../qualite.md), [protocole](../../non-fonctionnel.md), [exigences](../../../../specification/exigences-non-fonctionnelles.md) et [suivi](../../cycles/001/suivi.md).

Git avant rédaction, status --short --untracked-files=all, diff, diff --cached et diff HEAD. Index Git vide, neuf modifications significatives suivies et dix-neuf nouveaux fichiers produit, autres écarts de fin de ligne du générateur et douze documents de story hors produit. Diff --check réussi. Inventaire détaillé au [reçu](../../cycles/001/recu-initial.md). Recalcul SHA-256 des 28 fichiers conforme à build/inputs-3.json (empreinte a5a2c771562838cc63d16699af78a710547dc2b319ad0b529028c9810d2d87cf). Les compteurs initiaux du reçu sont dépassés. build/validation-plan/state.json révision 3, candidat e8697a925f434905531da237883895960cab58557bd53a044e91e2d0460a7175, ready et reserved faux.

**Gouvernance.** IAFlow 0.4.0, doctor, capabilities et plan test confirment la liaison locale, 18 extensions adaptées, aucune absente. Registre [missions](../../cycles/001/missions.json) valide par `python -B tools/workflow.py --missions docs/stories/062/cycles/001/missions.json` (0). dev062 puis fix062 distincts de review062 et second062. Extension compose.ui.yaml autorisée au registre. Reprise consommée, seconde revue défavorable. Audit062 indépendant de la réalisation. Budget de mission réduit à 12 min, modèle et coûts non mesurés. Pas de service, Docker, mutation Git ou produit. Uniquement cet audit et les prompts.

Faute de places au lancement, passes locales séquentielles selon les profils. Vague 1 périmètre et métier, 2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, 3 couverture, 4 revue des résultats de increment062, statique et NFR, sans exploration réelle autorisée. Vague 5 exclue en audit. Vague 6 traçabilité, gouvernance et synthèse locales. Planification locale selon qa_planification. Ces passes ne constituent pas des avis indépendants entre elles. Le parent garde les avis indépendants trace0178, govern0178 et synth0178 après émission du dossier.

## Traçabilité de la tâche 001

Les six critères sont obligatoires. L’ancienne story ne porte pas de ligne NFR, rapprochement manuel avec les 22 identifiants de son protocole. Les chemins de preuve ci-dessous concernent le candidat local.

| Critère | Attendu et risque | Test et observation | Conclusion |
|---|---|---|---|
| C1 | Conserver révision, preuves et essai exact, refuser essai expiré et toute promotion | TrackingReaderTest filtre l’origine et l’expiration. Simulation Python en mémoire sur #032, b89a066 devient 7fba426 avec preview active à tentative 1. Aucun appel de livraison identifié | Échec B01 |
| C2 | Référence datée immuable, dépendances, jalons, ajouts, retraits et reports | test_baseline_changes_and_evidence contrôle octets, vagues et tâches, Tracking.test.tsx vérifie Added, Removed, Deferred. Amorçage interrompu non couvert | Partiel B03 |
| C3 | Détail depuis projet, tâches, preuves, contrôles et décision. Séparer terminé, validé, intégré | ProjectTracking.tsx:54-127 et Vitest distinguent les états. Lecture directe de collect_story avec integration_history, douze archives, neuf intégrées au lieu de douze selon le [plan](../../../plan-implementation.md) | Échec B01, B02 |
| C4 | Mise à jour ≤ 6 s, état périmé à 15 s, reconnexion et désordre | useTracking.ts:7-58, Vitest sur horloge simulée et Python sur événements. Aucune latence intégrale en conditions réelles | Échec B01 et qualification V01 |
| C5 | Dénominateurs, inconnues, dépendances et choix sans délai inventé | Vitest vérifie 0/? et le passage de 1/2 à 0/2 bloqué. #001, #025 et #030 faussent le calcul de blocked en production potentielle | Échec B02 |
| C6 | Droits, confidentialité, focus et transition unique | JUnit teste accès avant lecture, Vitest la révocation et une mutation de région live. Aucun contrôle réel sur deux projets et leurs journaux | Partiel V01 |

| NFR | Critère | Oracle et preuve | État |
|---|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C6 | Tout au clavier, ordre et retour visibles, noms et rôles. Vitest vérifie bouton et retour au statut, arbre navigateur absent | Partiel |
| NFR-A-004 NFR-A-005 NFR-A-011 | C4 C6 | Message textuel Connection lost testé, contraste ≥ 4,5:1 et aucune nouvelle violation axe, indéterminés à examiner | Bloqué sur rendu |
| NFR-E-001 NFR-E-007 | C1–C6 | Parcours bureau automatisé dans web/tests/e2e/Tracking.test.ts, sans rapport | Bloqué |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C6 | Lecture autorisée puis refus sans effet, séparation et passage obligatoire par ProjectService. TrackingReaderTest utilise un double, frontière réelle non éprouvée | Partiel |
| NFR-S-002 NFR-S-006 | C6 | Données synthétiques, marqueur absent du JSON Python et du DOM simulé, journaux de succès et échec non vérifiés | Partiel |
| NFR-R-001 NFR-R-002 | C2 C4 | Dernier instantané intact si entrée corrompue, rejeu sans doublon dans test_tracking.py. Référence initiale interrompue non testée | Partiel B03 |
| NFR-R-004 NFR-R-005 | C4 | Vitest simule coupure, état périmé et retour. Pas de reprise intégrale observée | Partiel |
| NFR-C-006 | C1 C3 | Candidat, parents, pipeline, build et empreintes concordants requis. Substitution reproduite, clôtures omises, aucune qualification CI exacte | Échec |
| NFR-Q-001 NFR-Q-007 | Tous | Aucune erreur rapide, pas de nouvelle dépendance Gradle, comparaisons et détection de cycles à prouver | Partiel |
| NFR-Q-006 NFR-Q-009 | Tous | Revue ci-dessous. Tests de relance et de clôture individuelle présents, conflits à tentative égale et archives groupées absents | Revue faite, régressions à couvrir |

Pas de saisie, écriture concurrente utilisateur, mutation sensible, migration, modification de pipeline, promotion ou moteur de workflow. E5/E6, R3, S4 et autres obligations C/W hors périmètre. Zoom 200 %, tactile, autres moteurs, captures et IDE recommandés seulement. Aucune certification WCAG.

## Conception et contrat

ProjectDetail.tsx:99 monte le suivi par projet. Le GET /api/v1/projects/{projectId}/tracking ajoute 200, 403, 404, 503 sans modifier les mutations. ProjectTrackingResource.java:37-39 appelle projects.getProject avant lecture, no-store en succès. TrackingReader.java:40-105 borne à 4 Mio, valide projet, dates, formats et origine et masque les erreurs internes. Aucun secret observé à la lecture. Le client généré expose apiV1ProjectsProjectIdTrackingGet. build/increment062/contract-resolved.log confirme quatre différences d’hôte seules entre générations, localhost et 127.0.0.1, neutralisées par web/src/api.ts avec basePath vide. Code, commentaires et tests en anglais, libellés de données conservés.

- SOLID. Ressource, lecture, actualisation et rendu séparés. collect_story mêle arbitrage et projection, d’où B01. Étendre les formats de clôture dans integration_history sans modifier le consommateur. Pas de nouvelle hiérarchie. Le double de droits doit conserver le refus. Interface GET étroite, dépendances vers ProjectService et lecteur local, sans module supplémentaire.
- DRY. La liste de termes autorisés existe dans Python et Java. Vérifier leur concordance. Le filtrage serveur reste nécessaire malgré l’expiration côté vue.
- KISS et YAGNI. Le polling avec annulation évite une infrastructure de flux. Isoler la décision sur les identités contradictoires sans ajouter de mécanisme de livraison. Aucune abstraction spéculative requise.

## Diagnostics et exécution

Depuis la racine Windows x64, preuves dans build/increment062/ sauf mention contraire. Mesures du candidat local, aucune comparaison de référence disponible.

| Outil et périmètre | Commande, preuve | Sortie | Erreurs / avertissements | État |
|---|---|---|---|---|
| Gradle 9.9.4 JDK 25.0.5.1 compilation et JUnit | `.\gradlew.bat --offline -x installWeb --max-workers=2 checkstyleMain test --tests "*Tracking*"`, version.log, gradle-retry.log, build/test-results/test/TEST-org.jaalon.iacockpit.TrackingReaderTest.xml | 0 | 0 / inconnus pour compilation en cache | 4/4, aucun ignoré, 24 s |
| Checkstyle 10.26.1 | Même commande et `.\gradlew.bat --offline --max-workers=2 checkstyleTest -x installWeb --warning-mode all`, checkstyle-test.log, build/reports/checkstyle/{main,test}.xml | 0 | 0 / 0 | 8 + 28 fichiers, buildWeb Vite 7.3.8 réussi |
| TypeScript 5.9.3 | `npm.cmd --prefix web run check`, check.log | 0 | 0 / 0 | Réussi |
| ESLint 10.17.0 | `npm.cmd --prefix web run lint`, lint.log | 0 | 0 / 0 | Réussi |
| Vitest 4.1.12 | `npm.cmd --prefix web test -- Tracking`, test-retry.log | 0 | 0 / 0 | 4/4 en 2,24 s |
| Python 3.13.7 | `python -B tools/test_tracking.py -v`, python-retry.log et build/fix062-tests.log | 0 | 0 / 0 | 7/7 en 0,394 s à la reprise |
| JetBrains Project Default | Non mesuré | — | inconnus, faibles inclus | Facultatif |
| errors-v1 | Aucune paire de rapports javac, Checkstyle, TypeScript ou ESLint fournie à validation_summary.py | — | classes inconnues | Bloqué V01 |

Accès initial refusé au verrou Gradle (1), spawn EPERM Vitest et répertoire temporaire Python refusé. Reprises réussies, dépendances web déjà installées. Checkstyle des tests aussi vérifié localement après levée du refus, tâche en cache. Notifications externes de chargement natif Gradle/JNA et partage de classes JVM. Aucune conclusion de non-régression globale. Suites complètes, paquet et UI interdits après l’avis défavorable.

## Navigation, accessibilité et mesures

Chromium prévu à 320 × 800 et 1280 × 800. Aucun navigateur lancé, aucun results.json, trace, rapport axe ou rendu disponible pour ce candidat. Contrôles essentiels bloqués selon [le protocole](../../non-fonctionnel.md) et [la qualification](../../qualite.md).

| Écran, état, saisie et étapes | Attendu | Observé et gravité |
|---|---|---|
| Projet, pointeur puis clavier depuis le chargement, ouvrir Story tracking, story et preuves, revenir | Noms explicites, navigation complète, focus visible, aucun débordement | Bloquant. Tracking.test.ts:46-66 prépare Entrée et Tab avec focus programmatique. Parcours intégral non démontré |
| Détail ouvert pendant fusion, relance et expiration, clavier | Focus conservé, annonce unique, lien expiré retiré, contraste et axe conformes | Bloquant. Vitest simulé, Playwright non exécuté. L’analyse prévue extrait seulement violations |
| Panne puis reprise et révocation, clavier et pointeur | État daté, une ligne, purge et retour de focus, aucune mutation | Bloquant. Assertions prévues sur instantanés synthétiques injectés, sans mesure du collecteur réel |

build/fix062-measure.log, cinq collectes de 66 stories sur le dépôt local, 362, 256, 329, 297 et 216 ms. Préchauffage et charge non établis. Ce diagnostic ne mesure pas le délai jusqu’à l’écran. Revoir humainement les preuves après correction et surveiller les conflits CI, les archives non vérifiables et le retard de synchronisation.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | À corriger | fix_backend | — | Écarter une révision CI contradictoire |
| [B02](B02.md) | P1 | À corriger | fix_backend | — | Reconnaître les clôtures groupées documentées |
| [B03](B03.md) | P1 | À confirmer | fix_backend | — | Vérifier la reprise après interruption de la première référence |
| [V01](V01.md) | P1 | Contrôle bloqué | fix_outillage | [B01](B01.md), [B02](B02.md), [B03](B03.md) | Qualifier le candidat corrigé en environnement isolé |

## Conversion

Le contrôle initial proposait 002. B01 → 002, B02 → 003, B03 → 004 et V01 → 005 créées. Aucun réemploi de numéro. La tâche 001 reste inchangée et ouverte, elle porte le parcours global. Les tâches 002 à 004 ciblent les défauts de rejeu et de persistance du collecteur, attribués à fix_backend selon le mandat de ce profil. Les traiter en série dans cet ordre sur les fichiers partagés. La qualification 005 attend les trois décisions et un avis favorable. Aucun changement de contrat API ou exemple HTTP requis. Aucune tâche exécutée, aucune anomalie résolue.

Commande de reprise indicative après autorisation seulement, depuis la racine du worktree : `$validation-workflow-fr story 062 UI avec corrections fiche docs/stories/062/validation/2026-12-27-2149-0178e43/B01.md`.

Contrôle final depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/062/validation/2026-12-27-2149-0178e43/index.md --strict` et `python -B tools/workflow.py --story 062` réussis, sorties 0. Ordre correctif 002, 003, 004, 005. Prochain numéro 006. Inventaire en lecture seule, profils, dépendances, liens et empreinte de 001 vérifiés. Les 28 empreintes produit sont inchangées. État Git passé de 76 à 85 entrées avec les neuf documents prévus. Aucun ajout à l’index Git.

## Avis indépendants de fin de cycle

- trace0178 confirme les 28 empreintes produit sur la base 0178e43 et la présence des 22 exigences du protocole. La révision locale 3 reste sans réservation de suite complète.
- govern0178 confirme le périmètre des écritures. Les liens de relecture ont été ajoutés aux registres vérifiés. Les passes locales partagent le contexte de validation. Les durées et coûts individuels ne sont pas attestés.
- synth0178 confirme le NO GO. Les contrôles stricts portent sur le dossier. Les parcours réels manquants et les erreurs bloquantes restent ouverts.

increment062 confirme 7 tests Python, 4 JUnit, 4 Vitest, Checkstyle principal et tests, lint et typage. Voir build/increment062. La CI contradictoire à tentative égale et les trois archives non reconnues bloquent le suivi. L’interruption du premier enregistrement reste une hypothèse.

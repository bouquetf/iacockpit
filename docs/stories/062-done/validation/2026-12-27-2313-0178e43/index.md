# Validation UI de la story 062 — NO GO

27 décembre 2026 à 23 h 13, cycle 002, tentative 2. La révocation du premier projet empêche le chargement de la liste au second test Chromium. La qualification complète reste ouverte.

- Cause stable : tracking.ui.revocation-leak
- Cause stable : tracking.qualification.missing-evidence

## Candidat et méthode

., story/062, base HEAD 0178e4379410b3e75679900dbd180ee581db6d3c. [Plan errors-v1](../../cycles/002/plan.json), [suivi des exécutions](../../cycles/002/suivi.md), [mandats](../../cycles/002/missions.json), [audit précédent](../2026-12-27-2149-0178e43/index.md). build/validation-plan/state.json révision 6, candidat 4879b8dddde1cd56074a85358069bf2fc3cc27b439bf32dee44d9027b4397015, ready et reserved faux. Le SHA seul ne décrit pas le travail local.

Git status --short --untracked-files=all initial 99 entrées. Diff index vide, diff de travail effectif sur compose.ui.yaml, ProjectDetail, OutageAuthorizationService et six fichiers générés, autres écarts de fin de ligne. Hors suivi, collecteur Python, ressource et lecteur Java, instantané, composants et styles, modèles et documentation générés, tests Python, Java, Vitest et Playwright, soit 19 fichiers produit neufs en plus des 9 suivis modifiés. Documents de préparation, cycles, tâches et audits distingués du produit. Diff --check 0. SHA-256 des deux scripts conformes à build/reprise/004/hashes.txt. Rattachement complet des artefacts au paquet encore absent.

**Gouvernance.** iaflow doctor, capabilities et plan test confirment la liaison locale, 18 extensions adaptées et aucune manquante. `python -B tools/workflow.py --missions docs/stories/062/cycles/002/missions.json` valide les mandats (0). audit062 distinct de a622 à a625 et de leurs relecteurs r622 à r625 et inc622 à inc625. Les validations de 002 à 004 figurent au suivi, 005 reste ouverte. Budget déclaré 15 minutes, coût non mesuré.

Places réservées aux revues du parent. Passes locales séquentielles selon les rôles, sans indépendance entre elles. Vague 1 périmètre et métier, 2 régression, conception, robustesse, sécurité, performance, navigation et accessibilité, 3 couverture, 4 statique, exécution et vérification NFR sur preuves existantes, 5 exclue en audit, 6 traçabilité, gouvernance et synthèse. Planification locale. Pas de relance Docker, de service, de suite complète sans réservation ni de modification produit.

## Critères et couverture

[Story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md) et [exigences](../../../../specification/exigences-non-fonctionnelles.md). Association manuelle aux tâches 001 et 005 pour chaque ligne, complétée par les correctifs indiqués. Chemins de journaux relatifs à build/reprise/.

| Critère | Attendu et risque | Observation et preuve | État |
|---|---|---|---|
| C1 | Preuves et essai de la seule tentative autorisée, aucune livraison | 002/after032.log conserve b89a066 et écarte checks et preview contradictoires. Tracking.test.ts vérifie retrait après relance puis expiration et zéro mutation. Droits multi-projets incomplets | Partiel |
| C2 | Plan daté immuable, dépendances, jalons, ajouts, retraits et reports | 004/after.log teste interruption, concurrence et référence tronquée. Tracking.test.tsx couvre Added, Removed et Deferred | Ciblé |
| C3 | Détail et preuves, distinguer tâches, GO et intégration | 003/before.txt et after.txt rétablissent #001, #025 et #030 avec candidats distincts. Chromium vérifie GO puis intégration sur données injectées | Partiel |
| C4 | Actualisation ≤ 6 s, retard après 15 s, reprise sans doublon | live2.log mesure 5 356 ms une seule fois du signal CI à la tentative 2 via collecteur. Vitest couvre le retard. Playwright rejette l’ancien instantané et récupère après JSON invalide | Partiel |
| C5 | Totaux et inconnues, blocage explicite sans estimation | Vitest vérifie 0/?, Chromium passe de 1/2 à 0/2 bloqué. Collecte réelle sur deux stories synthétiques, une bloquée | Ciblé |
| C6 | Révocation, confidentialité, focus et annonce unique | GET tracking 403, purge, clavier et focus vérifiés séparément. Échec de la paire, journaux et annonces incomplets | B04 et V01 |

B01 (002), B02 (003) et B03 (004) résolus au niveau des défauts ciblés selon ces preuves, les tests de régression de tools/test_tracking.py et le [suivi](../../cycles/002/suivi.md). Aucun de ces correctifs ne qualifie à lui seul le parcours complet.

## Navigation et accessibilité

Chromium isolé, 320 × 800 puis 1280 × 800. `web/tests/e2e/Tracking.test.ts:7-100` crée un projet réel par API, injecte les instantanés, ouvre le projet et Story tracking par Entrée, atteint #001 par Tab puis Entrée. Pas de débordement horizontal, focus conservé après fusion et reprise, lien périmé absent, message Tracking unavailable après refus. Axe limité à .tracking sur l’état initial ouvert, zéro violation sur les essais réussis. Indéterminés non conservés par l’assertion. Contraste, visibilité du focus, annonces uniques, pointeur et autres états non qualifiés au sens du protocole. Aucune certification WCAG.

| Commande depuis la racine, variantes PowerShell -NoProfile -File | Sortie | Résultat et preuve |
|---|---|---|
| build/next062/ui.ps1 | 1 | ui.log, 320 passe en 31,5 s puis 1280 expire à la ligne 48 après 65 s. build/validation/iac-ui-af6cfff0e1e9/artifacts, traces réseau des deux largeurs, POST projets 201 dans les deux cas, GET liste 200 puis 403. Échec bloquant |
| build/reprise/single.ps1 | 0 | single.log, pile neuve iac-ui-5a8d73f31005, 1280 seul passe en 30,9 s |
| build/reprise/live.ps1 | 0 | live2.log, iac-ui-bb208daa31d4, mesure ponctuelle incluant attente simulée de 250 ms, après correction de l’argument du lanceur privé |

## Revue de conception et diagnostics

SOLID et DRY. ProjectTrackingResource réutilise ProjectService pour les droits. TrackingReader filtre le contrat, useTracking gère les annulations et la fraîcheur. Le client généré suit le GET, sans migration identifiée. KISS et YAGNI. Scrutation à 5 s et publication par instantané, sans flux supplémentaire. La reconstruction Git complexe reste couverte par les cas de clôture et de conflit. La fixture de refus partage un volume entre tests et conserve un état mutable au-delà de son scénario (B04). Aucun changement des contrôles de production justifié par cette panne. Code, commentaires et tests examinés en anglais. Aucun commit préparé.

Comparaisons locales de 0178e43 au candidat du suivi, profils LF/CRLF rapprochés après normalisation. build/validation062/summary.json et build/reprise/latest.log, quatre paires pass, zéro attente et régression, full et promotion faux. Les codes individuels non consignés sont inconnus.

| Outil et profil du projet | Fichiers base → travail | Erreurs / avertissements | Preuve sous build/validation062 et état |
|---|---|---|---|
| javac 25 | 76 → 80 | 0 / 0 | javac-ref.json et javac-cand.json, pass |
| Checkstyle 10.26.1 | 76 → 80 | 0 / 0 | checkstyle-ref.json et checkstyle-cand.json, pass |
| TypeScript 5.9.3 | 45 → 53 | 0 / 0 | tsc-ref.json et tsc-cand.json, pass |
| ESLint 10.17.0 | 34 → 38 | 0 / 0 | eslint-ref.json et eslint-cand.json, pass |
| JetBrains Project_Default | inconnu | inconnus, faibles compris | recommandé, non mesuré |

Depuis la racine, `python -B tools/test_tracking.py -v`, 15 succès en 1,372 s (004/after.log, code non imprimé). JDK 25, port de test 0, `.\gradlew.bat --offline --max-workers=2 -x installWeb checkstyleMain test --tests "*Tracking*"`, 4 succès, 25 s, sortie 0 selon suivi (quick.log). Avertissement de chargement natif Gradle externe. `npm.cmd --prefix web test -- Tracking`, Vitest 4.1.12, 4 succès en 2,49 s, sortie 0 selon suivi (web.log). Build, paquet, Checkstyle des tests et suites intégrales non attestés ensemble sur l’état final.

## Traçabilité non fonctionnelle

| Obligations de 001 et 005 | Critères | Attendu, observation et preuve | Conclusion |
|---|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C6 | Clavier, ordre, focus visible et noms. Assertions de rôle et focus ci-dessus, visibilité à vérifier | Partiel |
| NFR-A-004 NFR-A-005 NFR-A-011 | C4 C6 | Erreurs textuelles vérifiées, contraste ≥ 4,5:1 et analyse axe de tous les états manquants | V01 |
| NFR-E-001 NFR-E-007 | C1–C6 | Parcours bureau automatisé, paire en échec dans ui.log | B04, 006 |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C6 | Autorisations par projet, refus et purge testés, séparation et non-contournement à qualifier | V01 |
| NFR-S-002 NFR-S-006 | C6 | Marqueur exclu des données simulées, contrôle des journaux et réponses réelles incomplet | V01 |
| NFR-R-001 NFR-R-002 | C2 C4 | Référence préservée et rejeu idempotent, 004/after.log | Vérifié en cible 004 |
| NFR-R-004 NFR-R-005 | C4 | Erreur explicite et reprise après coupure sur instantanés injectés, single.log | Partiel |
| NFR-Q-001 NFR-Q-007 | Tous | Diagnostics sans erreur, frontières et détection des cycles à confirmer au build | V01 |
| NFR-Q-006 NFR-Q-009 | Tous | Revue ci-dessus et tests 002–004, régression de la paire à couvrir | B04, 006 |
| NFR-C-006 | C1 C3 | SHA, parents, pipeline, build et empreintes à rattacher au même paquet | V01 |

Périmètre des 22 obligations du protocole. Les recommandations IDE et visuelles ne bloquent pas. Aucun déploiement, migration ou modification de pipeline dans le diff.

## Fiches ouvertes

| ID | Priorité | État | Responsable | Prérequis | Résultat |
|---|---|---|---|---|---|
| [B04](B04.md) | P0 | À corriger | fix_interface | Aucun | Isoler le refus entre scénarios |
| [V01](V01.md) | P1 | Contrôle bloqué | fix_outillage | 002 à 004 terminées, B04 avant qualification finale | Qualifier le candidat complet |

## Conversion et vérification

Le contrôle initial proposait 006. B04 devient [006](../../story/task-006-done.md), parcours Playwright confié à fix_interface et qa_navigation. Le profil générique de correction a été refusé par le contrôle du plan et remplacé avant clôture. V01 reste [005](../../story/task-005-done.md), fix_outillage et qa_statique. Les prompts antérieurs et le plan figé restent intacts. L’ordre impératif 006 puis 005 est consigné ici et dans les fiches, obtenu par priorité au contrôle strict. Le graphe historique de 005 ne contient pas cette nouvelle dépendance. Préserver cet ordre dans le prochain plan. La tâche 001 demeure ouverte sans duplication. Aucun exemple HTTP requis.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/062/validation/2026-12-27-2313-0178e43/index.md --strict` et `python -B tools/workflow.py --story 062` réussis, sorties 0. Prochain numéro 007. Git final 103 entrées, dont les quatre nouveaux documents, index Git vide.

Reprise indicative uniquement après autorisation et nouveau mandat, `$validation-workflow-fr story 062 UI avec corrections fiche docs/stories/062/validation/2026-12-27-2313-0178e43/B04.md`. Aucune tâche lancée. Faire contrôler par un relecteur indépendant les traces et le rattachement au candidat avant toute décision d’intégration.
# Story 062, cycle 004 — NO GO

Le 28 décembre 2026 à 02 h 02, audit UI complet. La suite passe mais le résultat de cycle sans révision disparaît à réception du premier SHA CI de la même tentative. La non-attribution au SHA reste indispensable. [Reproduction B06](B06.md).

- Cause stable : tracking.cycle.unbound-verdict-lost

## Périmètre et méthode

[Story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification](../../../../specification/specification.md), [NFR](../../../../specification/exigences-non-fonctionnelles.md), [édition précédente](../2026-12-28-0025-0178e43/index.md). ., story/062, base, merge-base et HEAD 0178e4379410b3e75679900dbd180ee581db6d3c. Git status --short --untracked-files=all initial 135 entrées, index Git vide, diff --check 0. Dix fichiers suivis avec diff effectif dont Compose, ProjectDetail, génération, double CDI et test clavier. Autres statuts de génération sans diff effectif. Dix-neuf nouveaux fichiers applicatifs du collecteur aux tests, pilotage séparé.

build/suite4/ready.json et full/reserve.json concordent sur 6ecedd42ed00e9162de16c317bd4403bde902466ca1a460295c93e14acf20028, réservation révision 10. Vérification SHA-256 locale des 29 fichiers applicatifs et 11 documents, y compris consignes renommées. Seul web/tests/e2e/ui.test.ts diffère du gel suite3. Les preuves ciblées sur le suivi inchangé sont réutilisées. Actualiser le plan avant toute reprise après ajout de tâche.

[Registre](../../cycles/004/missions.json) valide par python -B tools/workflow.py --missions docs/stories/062/cycles/004/missions.json (0). [Suivi](../../cycles/004/suivi.md), [001](../../cycles/004/task-001.md), [005](../../cycles/004/task-005.md), [006](../../cycles/004/task-006.md), [007](../../cycles/004/task-007.md). Avis indépendants existants de qaaccessibilite624 et qaincrement624 avant suite, qastatique624 et qanavigation624 favorables dans leurs périmètres, exécution qaexecution624, storyrelecture624 défavorable sur 001. Mission distincte storyvalidation624, plafond 15 min, coût inconnu. Aucune autre mission déléguée autorisée. Passes locales séquentielles de périmètre et métier, régression, conception, robustesse, sécurité, performance, navigation et accessibilité, couverture, lecture des diagnostics et exécutions, NFR, trace, gouvernance, synthèse puis planification. Pas de nouvel avis indépendant par spécialité. Vague corrective exclue. Avis local gouvernance favorable au registre, traçabilité défavorable et synthèse NO GO pour B06.

## Critères et couverture

Tâches 001 et 005 communes. T désigne build/suite3/target, S build/suite3/stream/run3.log lignes 165–189, U build/suite4/full/ui.log et ui-summary.json. P est la sonde en mémoire de B06.

| Critère | Attendu | Observation et preuve |
|---|---|---|
| C1 | Tentative et SHA exacts, aucun essai périmé ni mutation | T écarte contradictions et anciens reçus, P ne lie rien au SHA inconnu du résultat. U retire le lien à la relance et à expiration. S 22 lectures sans mutation |
| C2 | Plan daté immuable et écarts | T couvre interruption, concurrence, ajouts et retraits, U montre le report de jalon |
| C3 | Détail, verdict, décision et intégration distincts | U montre 1/2 validé puis intégration de 0 à 1. P perd le verdict de cycle, échec B06 |
| C4 | Mise à jour cohérente en 6 s, retard après 15 s, reprise | T/live.log:321 mesure 4 903 ms collecte comprise sur un essai. S retard à 15 002 et 15 001 ms, reprise après 503. P perd une information sans changement de tentative |
| C5 | Dénominateurs, inconnues et choix fiables | T total inconnu, U dépendance bloquée puis levée. B06 peut rendre la décision ambiguë dans ProjectTracking.decision |
| C6 | Refus, confidentialité, focus et transition unique | S et U favorables dans les états testés ci-dessous |

| Exigences | Critères et tâches supplémentaires | Résultat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C3 C6, 006 007 | Navigation nommée, focus et adaptation vérifiés par U et S |
| NFR-A-004 NFR-A-005 NFR-A-011 | C4 C6, 006 | Erreurs textuelles U, contraste S minimal 7,79 pour 1 contre 4,5 requis, axe sans violation ni indéterminé sur panneau ouvert selon sonde 003 |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C6, 006 | ProjectTrackingResource.read vérifie les droits avant lecture. A et B puis refus 403, sans donnée croisée S. Pas de nouvelle voie directe identifiée |
| NFR-S-002 NFR-S-006 | C6, 006 | S marqueur absent des réponses et 74 lignes de logs, pile jetable retirée U |
| NFR-R-001 NFR-R-002 | C2 C4, 002–004 | T reprise atomique et rejeu sans doublon. Cas manquant de rapprochement P |
| NFR-R-004 NFR-R-005 | C4 | U JSON invalide, S 503 puis reprise |
| NFR-Q-001 NFR-Q-007 | Tous | Diagnostics sans erreur, verifyModules dans gradle.log |
| NFR-Q-006 NFR-Q-009 | C1–C6, 002–007 | Revue ci-dessous, régressions couvertes sauf scénario P à automatiser |
| NFR-C-006 | C1 C3, 002 003 | SHA et empreintes vérifiés localement. B06 exige de préserver la séparation. Pas de promotion ni de pipeline Jenkins à cette étape |

## Exécutions et UI

Racine du worktree, JDK 25. Lecture des journaux build/suite4/full et fichiers .status sans relance. Cibles héritées sous T et build/suite4/xml, python -B tools/test_tracking.py 15 réussites, Gradle Tracking 4, Vitest Tracking 4, codes individuels non établis ici.

| Commande | Code et durée | Preuve |
|---|---|---|
| npm.cmd --prefix web run check puis run lint | 0 puis 0, 1,97 et 1,98 s | check.log, lint.log |
| npm.cmd --prefix web test | 0, 6,66 s | vitest.log, 94/94 sur 12 fichiers |
| .\gradlew.bat --offline --max-workers=2 --no-build-cache --rerun-tasks build | 0, 135,07 s | gradle.log, xml-summary.json, 38 tâches, 160/160, 21 suites, aucun ignoré |
| powershell.exe -NoProfile -File build/suite3/ui.ps1 | 0, 267,89 s | U 48/48 sans omission ni instabilité, variante de validate-ui.ps1 avec réseau isolé |

Chromium, build/validation/iac-ui-352f510f6c24, cas 10 et 11. Projet réel isolé, données de suivi injectées, droits simulés. À 320 et 1280 × 800, ouverture au clavier, essai, expiration, reprise et fusion avec focus maintenu. Visibilité après dépôt JSON en 4 838 et 4 833 ms. Révocation 403 puis liste 200 avec repositionnement du focus par le test. S complète au clavier et au pointeur, focus restauré et une mutation de région live par fusion et largeur. Cas 29 et 34 à 320 px depuis Alpha et B, quatre Tab vers Story tracking puis Tab vers Edit Review, Maj+Tab et Tab, liaison et conflit réussis. B05 et V01 levés sur ce candidat, B04 confirmé corrigé. B01 à B03 restent couverts par T. Aucun échec UI dans U. P vérifie le collecteur seul. Lecteur d’écran, masquage partiel du contour, axe exhaustif, charge longue et IDE non mesurés. Pas de certification WCAG.

## Conception et diagnostics

SOLID et DRY, droit centralisé dans ProjectService, filtrage dans TrackingReader et annulation dans useTracking. KISS et YAGNI, interrogation à 5 s et expiration locale. Le prédicat same_candidate confond visibilité du résultat et attribution au candidat. Une réutilisation directe du verdict influencerait validated et decision. Aucun changement de migration ou de pipeline requis. Code, commentaires et tests examinés en anglais. Surveiller les quatre packages partagés signalés par Quarkus.

errors-v1, build/validation062/provenance.json, summary.json, *-ref.json et *-cand.json. Empreintes statiques c9f227c2de47 → cc58e36077dc. Quatre comparaisons pass, zéro attente, zéro régression, full et promotion faux. Aucun diagnostic dans les huit rapports. javac 25 et Checkstyle 10.26.1 sur 76 → 80 fichiers chacun, TypeScript 5.9.3 sur 45 → 53, ESLint 10.17.0 sur 34 → 38. Codes individuels inconnus.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B06](B06.md) | P1 | À corriger | fix_backend | Aucun | Conserver le verdict du cycle sans valider le SHA CI |


## Conversion et reprise

Contrôle initial B06 sans affectation. Création de 008 et de son exemple HTTP pour B06, sans dépendance ni réemploi. La tâche de réalisation 001 reste ouverte en attente de cette vérification distincte. Ordre 008, prochaine 009. Profils fix_backend et qa_robustesse vérifiés. Vérifier en revue humaine la portée du verdict affiché et surveiller les transitions de tentative. Aucun changement de produit, de test ou de registre.

Après normalisation du titre de fin, python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/062/validation/2026-12-28-0202-0178e43/index.md --strict réussit (0). python -B tools/workflow.py --story 062 réussit (0) avec avertissement de correspondance NFR historique, revue manuelle ci-dessus. Git final 139 entrées dont quatre nouveaux documents, index Git vide et diff --check 0.

Sur mandat ultérieur uniquement, $validation-workflow-fr story 062 UI avec corrections fiche docs/stories/062/validation/2026-12-28-0202-0178e43/B06.md.
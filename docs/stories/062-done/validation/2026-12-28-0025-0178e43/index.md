# Story 062, cycle 003 — NO GO

28 décembre 2026 à 00 h 25, audit UI du travail local sur story/062, .. Deux parcours clavier obligatoires sur 48 scénarios Chromium échouent au même arrêt de tabulation. Le suivi lui-même passe aux deux largeurs. La qualification globale reste incomplète.

- Cause stable : tracking.ui.action-tab-order
- Cause stable : tracking.qualification.missing-evidence

## Périmètre et avis

[Story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [exigences](../../../../specification/exigences-non-fonctionnelles.md), [audit précédent](../2026-12-27-2313-0178e43/index.md). HEAD et référence 0178e4379410b3e75679900dbd180ee581db6d3c. Git status --short --untracked-files=all initial 116 entrées, index Git vide, diff --check 0. Neuf fichiers suivis avec diff effectif (compose.ui.yaml, ProjectDetail, OutageAuthorizationService, client généré), autres écarts de fins de ligne. Dix-neuf nouveaux fichiers produit dont collecteur Python, Java, composants, modèles, documentation générée et tests. Dossiers de pilotage séparés.

build/inputs-7.json et build/suite3/ready.json ont les mêmes entrées. SHA-256 recalculés conformes pour les 28 fichiers applicatifs. [Reçu 005](../../cycles/003/task-005.md) pour les dix consignes au gel. Chemins suivants sous build/suite3 sauf précision. Réservation full/reserve.json révision 8, candidat 1188353e4259023b292956a94395ad3e6ff363abb93efb3a0554f56be8a40679. La rédaction de la nouvelle consigne impose de rafraîchir le plan avant toute reprise.

[Registre](../../cycles/003/missions.json) valide par python -B tools/workflow.py --missions docs/stories/062/cycles/003/missions.json (0). [Chronologie](../../cycles/003/suivi.md), avis gouvernance favorable au registre et trace3 défavorable au candidat selon le coordinateur. stat62c3 et inc62c3 défavorables. Mission storyvalidation062 distincte des auteurs, 40 min prévues, coût inconnu. Mandat sans sous-délégation ni relance. Passes locales séquentielles de périmètre et métier, régression, conception, robustesse, sécurité, performance, navigation et accessibilité, couverture, lecture des exécutions et diagnostics, NFR, trace, gouvernance, synthèse et planification. Elles ne constituent pas des avis indépendants supplémentaires. Vague corrective exclue.

## Matrice de traçabilité

Tâches [001](../../cycles/003/task-001.md) et [005](../../cycles/003/task-005.md) pour toutes les lignes. T = target/python-retry.log et vitest-retry.log, U = full/ui.log et web/tests/e2e/Tracking.test.ts, S = stream/run3.log lignes 165–189. Données synthétiques, projets réels en pile isolée, refus par double CDI, événements Git et CI simulés. Les instantanés injectés de U ne mesurent pas la collecte.

| Critère | Attendu | Preuve et portée |
|---|---|---|
| C1 | Preuves autorisées de la bonne tentative sans livraison | T rejette les contradictions CI et les reçus altérés. U retire le lien à la relance puis à expiration. S confirme 22 lectures sans mutation |
| C2 | Plan daté immuable et écarts | T couvre concurrence, interruption et troncature de référence, ajouts et retraits. U affiche Deferred après modification du jalon |
| C3 | Détail et états distincts | U ouvre #001, distingue validation 1/2, intégration 0/2 puis 1/2. S atteint les preuves et revient au résumé. T vérifie les clôtures groupées |
| C4 | ≤ 6 s, retard après 15 s, reprise | target/live.log:321 mesure 4 903 ms du signal au rendu via collecteur, un échantillon. S mesure 15 002 et 15 001 ms, reprise après 503, doublons écartés. U rejette le retour arrière |
| C5 | Totaux et inconnues explicites | T vérifie le dénominateur inconnu. U passe de 1/2 bloqué à 0/2 après intégration, sans délai inventé |
| C6 | Droits, confidentialité, focus et annonce unique | S confirme purge, focus restauré et une mutation de région live par fusion et largeur. U échoue sur deux parcours adjacents, B05 |

| Obligations | Critères | Attendu et observation |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C3 C6 | Commandes nommées accessibles au clavier, focus ordonné et visible. S et U ciblés favorables, ordre des actions en échec B05, 007 |
| NFR-A-004 NFR-A-005 NFR-A-011 | C4 C6 | Erreurs textuelles U, contraste minimal S 7,79:1 supérieur à 4,5 sur GO, retard, panne et révocation. Axe S sur panneau ouvert sans violation ni indéterminé aux deux tailles |
| NFR-E-001 NFR-E-007 | C1–C6 | Parcours bureau et automatisation Playwright, U 46/48, B05 |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C6 | Contrôle serveur avant lecture dans ProjectTrackingResource.read, A et B 200 puis refus 403 y compris liste, aucune donnée croisée S. Portée limitée à la passerelle isolée |
| NFR-S-002 NFR-S-006 | C6 | Marqueur absent des réponses et de 74 lignes de journaux S, piles jetables |
| NFR-R-001 NFR-R-002 | C2 C4 | T préserve la référence et rejoue sans doublon, 004 |
| NFR-R-004 NFR-R-005 | C4 | Message de coupure et reprise après JSON invalide U et 503 S |
| NFR-Q-001 NFR-Q-007 | Tous | Aucune erreur comparée, frontières et cycles contrôlés par verifyModules dans full/gradle.log |
| NFR-Q-006 NFR-Q-009 | Tous | Conception ci-dessous, régressions 002–006 couvertes, B05 à traiter |
| NFR-C-006 | C1 C3 | Empreintes locales et SHA vérifiés. Nouvelle qualification du candidat corrigé à obtenir via V01, aucune attestation de livraison Jenkins |

## Exécution et UI

Commandes antérieures depuis la racine, JDK 25. Preuves full/*.status et journaux homonymes. Premières erreurs locales de droits en cible levées, deux essais de préparation stream suivis de run3 réussi. Codes absents des journaux ciblés inconnus.

| Commande | Sortie et durée | Résultat |
|---|---|---|
| python -B tools/test_tracking.py, Gradle test ciblé Tracking, npm.cmd --prefix web test -- Tracking | voir target et reçu 001 | 15 Python, 4 Java, 4 Vitest réussis |
| npm.cmd --prefix web run check puis run lint | 0 et 0, 6,33 et 6,35 s | Aucune erreur |
| npm.cmd --prefix web test | 0, 18,59 s | 94/94 sur 12 fichiers |
| .\gradlew.bat --offline build | 0, 293,65 s | 160/160, 21 suites, zéro ignoré selon full/xml-summary.json. Avertissements de packages partagés Quarkus à surveiller |
| powershell.exe -NoProfile -File build/suite3/ui.ps1 | 1, 272,03 s | Variante réseau isolé de validate-ui.ps1, 46 réussites, 2 échecs sans omission |

Chromium 320 × 800 au clavier et 1280 × 800 au pointeur puis clavier, S. Tab, Entrée et Maj+Tab entre story, essai, preuves et résumé. U teste les deux tailles au clavier, sans débordement à l’ouverture, focus maintenu après fusion et reprise. Révocation 403 suivie du rétablissement de liste 200 aux deux tailles en 31,2 puis 31,3 s. [006](../../cycles/003/task-006.md), 006/before.log et probe.log confirment l’ancien 403 et la protection du marqueur étranger. B04 levé en cible, 006 ouverte jusqu’au succès global. B01 à B03 restent couverts par T, tâches 002 à 004 terminées.

Échec bloquant à 320 × 800 sur Alpha et B. Ouvrir le projet puis quatre Tab, focus visible sur Story tracking au lieu de Edit Review. Captures vérifiées dans build/validation/iac-ui-4d53761239f0/html/data (83724390… et d63adda4…), traces et contextes sous artifacts. La suite s’arrête avant l’édition dans les deux cas. Aucun piège clavier démontré. Lecteur d’écran, axe exhaustif de tous les états et charge prolongée non vérifiés. Aucune certification WCAG.

## Conception et diagnostics

SOLID et DRY, ProjectService centralise le droit, TrackingReader filtre les instantanés et useTracking gère annulation et fraîcheur. KISS et YAGNI, interrogation à 5 s sans flux persistant, expiration locale même en attente. L’insertion de ProjectTracking avant Actions fragilise deux séquences identiques à nombre fixe de tabulations. GET sans mutation, client généré cohérent, aucune migration ou modification de pipeline identifiée. Code, tests et commentaires examinés en anglais.

errors-v1, build/validation062/provenance.json, summary.json, fichiers *-ref.json et *-cand.json. Empreintes statiques c9f227c2de47 → 02c6a7191b15 distinctes du gel de suite. Quatre comparaisons pass, zéro attente ou régression, full et promotion faux. Aucun diagnostic dans les quatre paires. javac 25 et Checkstyle 10.26.1 sur 76 → 80 fichiers chacun, TypeScript 5.9.3 sur 45 → 53, ESLint 10.17.0 sur 34 → 38. Codes individuels inconnus. JetBrains recommandé, mesures inconnues.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B05](B05.md) | P0 | À corriger | fix_accessibilite | Aucun | Rétablir les deux parcours clavier |
| [V01](V01.md) | P1 | Contrôle bloqué | fix_outillage | Qualification après B05 | Qualifier le candidat corrigé |
## Conversion et reprise

Contrôle initial B05 sans affectation, V01 déjà rattachée. Création de [007](../../story/task-007-done.md) pour B05, fix_accessibilite et qa_accessibilite. Réemploi de [005](../../story/task-005-done.md) pour V01, fix_outillage et qa_statique. Conserver 001 et 006 ouvertes sans duplication. Aucun exemple HTTP nécessaire.

python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/062/validation/2026-12-28-0025-0178e43/index.md --strict réussit (0), ordre proposé 007 005 006, prochain 008. python -B tools/workflow.py --story 062 réussit (0), correspondance NFR ancienne vérifiée manuellement ci-dessus. L’ordre de contrôle ne modifie pas les dépendances historiques. Le prochain plan doit placer 007 avant la qualification 005, conserver le correctif 006 et partager une seule preuve finale entre 007, 006 et 005 avant décision sur 001. Faire contrôler l’ordre de focus, la fraîcheur des preuves et le nouveau gel par des relecteurs indépendants.

Git final 120 entrées, quatre ajouts documentaires, index Git vide et diff --check 0. Aucun lancement de correction. Reprise indicative sur nouveau mandat uniquement, $validation-workflow-fr story 062 UI avec corrections fiche docs/stories/062/validation/2026-12-28-0025-0178e43/B05.md.
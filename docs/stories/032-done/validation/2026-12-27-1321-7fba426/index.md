# Story 032 — 27 décembre 2026 à 13 h 21 - GO avec réserves

Les trois critères et les contrôles requis du périmètre projet passent. Les réserves concernent les sondes historiques Jenkins hors qualification du module et l’absence de contextes distincts pour chaque spécialité. Aucune anomalie produit démontrée ni correction à ouvrir. Aucune autorisation de promotion.

## Candidat et revue

Story [032](../../story.md) entière, [tâche 001](../../story/task-001-done.md), [plan](../../cycles/001/plan.json), [protocole](../../non-fonctionnel.md), [UC-06](../../../../specification/specification.md), [référentiel](../../../../specification/exigences-non-fonctionnelles.md). Première édition. Windows 11, story/032, base commune et HEAD 7fba4269527ac24a3320c2a5803f69e3cb930b2f. Index Git vide de changements, 34 chemins suivis modifiés ou supprimés et 42 fichiers non suivis avant rapport. Empreintes avant publication locale, référence 636881202dca2e56c6a97dae4642e40a1d65dece8972aa595e619665c306fcaa et candidat 406f0e49c945030e5e0f1c7c4e2eaebd35a4bf78a4b941bc70549f0e36844225. Les rapports ajoutés modifient ensuite l’empreinte globale.

Vagues 1–3. Carte et critères par qa_perimetre et qa_metier. Revue des risques de compatibilité, conception, concurrence, droits, temps de réponse et interface selon qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation et qa_accessibilite. Oracles qa_couverture ci-dessous. Sur 22 classes déplacées, 21 identiques à la base après normalisation des fins de ligne. Seule ProjectResource perd la route actions et ses dépendances. Les scripts CI suivent les chemins et diagnostics de graphe sous mandat b1. Pas de modification étrangère identifiée. Code et tests ajoutés en anglais.

- SOLID. ProjectActionsResource:22–43 compose au serveur la lecture transversale. ProjectService reste substituable via le port restreint ProjectReferences de foundation. La dépendance technique passe par infrastructure, sans classe action dans workspace.
- DRY. Contrôle du propriétaire conservé dans SecurityGateway, réutilisation des instantanés ReplayAssertions. Les libellés de diagnostic dupliqués dans ci/evidence.py sont couverts par ModuleReportTests.
- KISS. Même transaction, tables et types. Pas de nouvelle requête dans la route déplacée. L’option includeLinked reste fausse par défaut.
- YAGNI. Aucune migration ou hiérarchie spéculative. Surveiller les packages répartis entre modules lors des tests et l’écart éventuel des diagnostics Gradle avec le lecteur CI.

## Matrice qa_trace et qa_nonfunctional

Toutes les lignes produit concernent 001. Les preuves abrégées sont sous build/032, les classes de tests sous build/test-results/test. La story historique ne porte pas de ligne NFR, rapprochement manuel avec la tâche et le protocole.

|Critère et source|Attendu et cas contraire|Observation et preuve|
|---|---|---|
|C1|Créer vide, renommer sans changer d’identité, référence typée|ProjectResourceTest.emptyProjectRejectsStaleUpdatesAndForbiddenReferencesWithoutWrites, UUID conservé, ETag 1, tableau vide, 412 sans écriture. ProjectReferencesTest relit le propriétaire à chaque appel et expose la révision 8.|
|C2, NFR-Q-007|Route serveur compatible, aucun cycle ni lien interdit|GatewayBoundaryTest, verifyModules et graph.log, rejet workspace vers gateway et racine, détection d’actif absent, OpenAPI et 9 fichiers identiques. client.log, 35 fichiers régénérés sur copie conformes.|
|C3, NFR-S-001 NFR-S-003 NFR-S-007|Droits et liens historiques, refus interprojets|ProjectResourceTest et GatewayBoundaryTest, lecture et rattachement interdits sans mutation. restart.log, autre propriétaire refusé en 404 avant et après redémarrage, même lien et même UUID de l’incubation à CLOSED révision 4 avec pause et reprise.|
|C1–3, NFR-S-002 NFR-S-004 NFR-S-006|Confidentialité, audit et isolation|restart.py et restart.log, marqueur absent des erreurs, journaux applicatifs et rapport Chromium, PostgreSQL 17 jetable. AuditLogTest et instantanés de refus, contrôle des effets et traces.|
|C1 et C3, NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-005|Rejeu unique, conflit, reprise cohérente|restart.log et second-restart.log, arrêts après validation, relecture identique et mutations rejouées une seule fois. ProjectResourceTest couvre aussi concurrence et révision périmée. Pas de panne injectée au milieu du commit.|
|C1–3, NFR-Q-001 NFR-Q-006 NFR-Q-009|Aucune erreur nouvelle, conception et régression vérifiées|Grille ci-dessus et diagnostics ci-dessous. retry-red.log puis retry-green.log, chemin de sonde et trois diagnostics en échec avant adaptation, 24 tests ciblés verts ensuite.|
|C1 et C3, NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007|Clavier, noms, focus, usage ordinateur|workflow.test.ts:209, création puis édition par Entrée, champ Name ciblé, projet vide renommé, retour au projet historique par son UUID. ui.test.ts:126, Tab et Entrée. restart.log, 10 succès dont parcours au pointeur de rattachement ligne 355.|
|C1, NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-005 NFR-E-006 NFR-R-004|Erreurs lisibles, contraste ≥ 4,5, axe, brouillon et reprise sans double envoi|project-errors.test.ts:75, messages et focus après conflit à 320 px, mesure du bouton actif. ui.test.ts:283 et 890, attente 403 et reprise simulées sans perte de saisie. browser.json, axe sur liste vide simulée et détail. Voir suite complète ci-dessous.|

Mesure exploratoire de GET sur données historiques, restart.log. Premier appel puis trois suivants en ms et mémoire du processus. Base 10,81 / 6,16 / 6,37 / 5,78 et 317,07 Mio. Extraction 123,89 / 6,97 / 6,99 / 16,29 et 293,90 Mio. États de chauffe différents, aucun seuil. Surveiller latence initiale, 403/404, conflits et anomalies de liens sans journaliser les contenus.

## Vague 4, commandes depuis la racine

|Outil et profil errors-v1|Référence puis candidat, même périmètre logique|Codes, erreurs et avertissements des outils|Rapports|
|---|---|---|---|
|javac Temurin 25.0.5.1, release 25 et Xlint all|68 puis 70 fichiers Java, compileJava et compileTestJava|0/0, aucune erreur ni alerte javac|ref-gradle.log, pack-final.log, audit-build.log|
|Checkstyle 10.26.1, config/checkstyle/checkstyle.xml|checkstyleMain et checkstyleTest, 68 puis 70 fichiers|0/0, zéro erreur ou alerte|XML build/reports/checkstyle de chaque module et de ref|
|TypeScript 5.9.3, tsconfig.json|npm.cmd --prefix web run check, 40 puis 40|0/0, zéro erreur ou alerte|ref-ts.log, ts.log|
|ESLint 10.17.0, eslint.config.js|npm.cmd --prefix web run lint, 28 puis 28|0/0, zéro erreur ou alerte|ref-lint.log, lint.log|
|IDE|Non recueilli, recommandé Q4|inconnus, faibles comprises|aucun|

Copie de référence par git archive, dépendances verrouillées. Snapshot stable lors de la comparaison. tools/validation_summary.py --target 7fba426 --policy errors-v1 avec quatre paires --reports <outil>-reference.json et <outil>-candidate.json, code 0, pass, 4 appels, 0 en attente, aucun diagnostic dans les cinq classes, audit-summary.txt. Hors outils, avertissements JVM sur accès natif et partage des classes, Quarkus signale project, gateway et audit répartis entre application de test et modules, et gateway dans l’image de test avec alternative CDI.

- Gradle 9.9.4, .\gradlew.bat --version après accès au cache, lanceur et daemon 25. Contrôles ciblés verifyModules et test, fast.log 5 et target.log 24, code 0. .\gradlew.bat build --continue --warning-mode all, code 0, 8 tâches exécutées et 26 à jour dont compilation déjà forcée dans pack-final.log. Packaging réussi, 18 suites et 143 tests, aucun ignoré ou en échec. Pas de sources integrationTest séparées.
- npm.cmd --prefix web test, Vitest 4.1.12, code 0, 9 fichiers et 80 tests. audit-web-final.log. Première tentative limitée par EPERM, idem WinError 5 dans les tests Python, codes 1 remplacés après accès aux répertoires temporaires et sous-processus.
- Python 3.13, python -B -m unittest ci.test_build ci.test_broker, code 1, 94 succès sur 100. audit-ci-final.log, six erreurs de préparation de réseaux Docker dans BuildTests, plages d’adresses épuisées. Les contrôles de chemins et messages de la story ont réussi. Les six sondes Jenkins sur TRUST bf0c614 concernent annulation, arrêt d’agent, défauts historiques, isolation et redémarrage de l’observateur. Elles ne qualifient pas le contenu local 032. Aucun réseau préexistant supprimé.

### Interface, résultats vérifiés

powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, code 1 avant les tests par épuisement des réseaux automatiques (audit-ui.log). Après inventaire des routes et réseaux, powershell.exe -NoProfile -File build/032/validate-ui.ps1, seule surcharge Compose build/032/network.yaml sur 10.232.32.0/28, code 0. Pile supprimée par le script, sans purge globale. audit-ui-private.log et build/validation/iac-ui-732eccd5eccb/{results.json,html/index.html,artifacts}.

Chromium, 44/44 en 34,07 s, aucun ignoré, instable ou échoué, 44 traces. À 1280 × 720, création, sélection, renommage, réouverture et rattachement au clavier et au pointeur selon la matrice. UUID, états et liens restitués avec stockage réel. À 320 × 800, reprise au clavier, focus visible, retour d’erreur et contraste conformes aux assertions. Listes simulées à 320 × 800 et 1440 × 900. Six pièces axe décodées, deux listes vides, détail, rattachement, refus et lien établi, aucune violation et aucun contrôle indéterminé.

## Vague 6, gouvernance et limites

[Registre](../../cycles/001/missions.json) valide par python -B tools/workflow.py --missions docs/stories/032/cycles/001/missions.json, code 0 avant et après contrôles. [Suivi](../../cycles/001/suivi.md), mandats distincts a1/r1 et b1/s1, incrément i1. Contexte story_validation distinct des auteurs, quatre places occupées lors des vérifications. Passes locales séquentielles selon les TOML, incluant qa_statique, qa_execution, qa_trace, qa_governance, qa_synthese et qa_planification. Ces avis ne sont pas indépendants entre eux. Demande de contre-lecture au parent pour trace, gouvernance et synthèse. Aucune auto-approbation d’intégration.

W1 à W5, W7 à W9 appliquées selon le référentiel. Périmètre CI limité au suivi des chemins et à la traduction des messages. Aucune évolution de l’admission, des quotas, du stockage, de la promotion ou des réseaux du cluster, donc pas de qualification NFR-C du cluster exigée par 032. Les tests de compatibilité ci.test_broker.QualificationTests et ci.test_build.ModuleReportTests restent requis et passent. Les six scénarios historiques bloqués sont à reprendre séparément avec ressources disponibles pour la qualification CI. Pas de nouvelle obligation issue des explorations. Zoom, tactile, autres moteurs et inspection IDE restent non mesurés. Pas de certification WCAG.

Mission locale du 27 décembre 2026 à partir de 13 h 14, durée inférieure à 20 minutes, coût non exposé. git diff --check et python -B tools/workflow.py --story 032, codes 0. Empreinte globale stable en fin de tests, avant ajout du dossier. Écritures limitées aux sorties de validation et au dossier, aucun changement produit, aucune vague de correction, aucune publication. La décision et les contrôles de livraison sur commit appartiennent au parent.

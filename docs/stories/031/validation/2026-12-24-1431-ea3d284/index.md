# Story 031, cycle 004 - NO GO

24 décembre 2026, audit de [031](../../story.md) dans . sur story/031-gateway. HEAD et base commune ea3d284024e95854b2528c796fabc70f80e22c11. Le [plan](../../cycles/004/plan.json) fixe regressions-v1. Six WARNING Java nouveaux bloquent. Aucun échec métier observé sur les cas vérifiés. La tâche 004 reste réservée au contrôle final.

- Cause stable : quality.jetbrains.formula-owner
- Cause stable : quality.jetbrains.inject-spy
- Cause stable : quality.jetbrains.cdi-datasource

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B06](B06.md) | P1 | à corriger | fix_backend | — | Projection propriétaire |
| [B07](B07.md) | P1 | à corriger | fix_backend | — | Quatre espions de test |
| [B08](B08.md) | P1 | à corriger | fix_backend | — | Injection CDI de test |
| [B02](B02.md) | P1 | contrôle bloqué | fix_outillage | [B06](B06.md), [B07](B07.md), [B08](B08.md) | Réinspection du candidat corrigé |

## Fraîcheur et réemploi

Git sans changement indexé, 113 entrées initiales dont 69 de suivi et 5 IDE locales écartées. Diff local et base identiques, 22 modifications produit, 16 ajouts et un retrait. git diff --check code 0. Dans build/validation, manifeste 031-004-4 SHA-256 FC525C7848AC9C9BE637C738B187EFA9328560998F4C597EC5F3847F59B0E937. python -B build/validation/031-003-check.py code 0, 39 chemins identiques aux copies 003 testées et inspectées. Les cinq différences avec 002 sont des tests Java. La comparaison bf0c614 → HEAD ne modifie que web/tests/components.test.tsx dans les entrées applicatives hors incrément. CI et outillage ont évolué, sans conclusion sur Jenkins. Les commandes historiques ci-dessous concernent uniquement les entrées inchangées.

B01 levé par [003](../../cycles/004/task-003.md) avec le correctif intégré de 026. B03 à B05 restent clos selon [le rapprochement précédent](../2026-12-23-1658-bf0c614/index.md) et les contrôles Java identiques. Pour B02 le délai TypeScript est résolu, voir [004](../../cycles/004/task-004.md). La cause historique d’inspection manquante ne s’applique plus. Les matrices suivantes reprennent les résultats vérifiés du cycle 003, y compris les limites des traces. Aucun rejeu des suites, navigateur ou IDE pendant cet audit.

## Conception

- Responsabilités, inversion et duplication. La politique de décision est séparée des adaptateurs HTTP et de la transaction. La dépendance Gradle est unidirectionnelle. Action.java:27 projette cependant projects.owner_id via @Formula. ActionService:56–60 et ProjectService:51–60 appliquent chacun le contrôle de référence. Le SQL échappe au test des imports. Pour les extractions 032 et 033, préserver la cohérence de lecture et les deux requêtes mesurées pour 1, 10 et 100 liens en groupant les références dans le port. Cette contrainte existante du découpage progressif ne démontre aucune divergence de droits.
- Extension, substitution et ségrégation. Access:28–49 ferme la liste des opérations et alias, avec deux petits ports et un adaptateur de refus. Toute ancienne extension Java hors dépôt doit remplacer l’ancien AuthorizationService par gateway.policy.AuthorizationService et adopter Access. Consommateurs internes adaptés.
- Simplicité et besoin actuel. ActionService:105–118 sépare réautorisation et révision neuve. AuditService:19–35 et la clé SQL assurent l’écriture commune sans service distant. Les tests de parcours exercent les droits serveur sans les dupliquer.

## Matrice métier et non fonctionnelle

| Critère et risque | Preuve et oracle | Résultat et limites |
|---|---|---|
| C1, dépendance inverse ou entité exposée | build.gradle.kts:147, gateway/build.gradle.kts:7, GatewayBoundaryTest:32, GatewayPolicyTest:55 | Vérifié. Application → gateway → foundation. ProjectService:51–60 fournit ProjectRef avec identité et révision, consommé par ActionService:266. |
| C2, GW-01 local, lecture partielle ou autre propriétaire | ActionResourceTest:297,331,342,439,673,716 et GatewayPolicyTest:20–50 | Vérifié pour les deux alias. Lecture d’une version complète, référence transférée masquée sur les deux GET. Refus de politique 403, absence ou propriétaire différent 404. |
| C2, GW-02, autorisation indisponible ou retirée | GatewayTest:31,50, DefaultGatewayTest, ReplayAssertions:18–77 et parcours panne ci-dessous | Refus sans accès de secours ni restitution au rejeu interdit. 503 vide, aucun succès indu observé. Pas de nouvelle dépendance externe repérée. |
| C3, CONC-01, deux commandes synchronisées sur révision 7 | MutationAssertions:62–138 dans FreshMutationTest et UpgradedMutationTest, dix répétitions par état PostgreSQL 17 vide puis depuis V1.3.0 | Vérifié. PATCH gagnant 200 et lien rejeté 412 avec ETag 8, un résultat réussi, un audit, un événement et aucun lien. Rejeu initial sans doublon. Aucune écriture partielle après panne injectée après flush. PATCH sans effet sans événement. |
| C3, compatibilité | V1.4.0__mutation_events.sql:1–8, FlywayMigrationTest, UpgradedMutationTest et comparaison des paquets bf0c614 et candidat selon [le reçu initial](../../cycles/001/task-002.md) | Migration additive et unicité type, identité, révision. Projet, action et lien préservés. Réponse historique vérifiée en SQL, sans rejeu HTTP historique. |
| Latence exploratoire, aucun seuil de décision | GET projet, Java 25 et PostgreSQL 17, 10 préchauffages puis 3 × 100. reads.json sous tmp/iac031-dca4495cd824 et tmp/iac031-409fa5596348 du dépôt principal | p50/p95 en ms, base 5,573/24,936 · 4,697/27,411 · 4,030/26,752. Candidat 6,498/25,210 · 7,763/16,950 · 4,459/24,357. Dispersion variable, aucun gain établi. |

## Parcours Chromium

| Écran, état et saisie | Étapes et attendu | Observé et preuve |
|---|---|---|
| Projet, 320 × 800 et 1280 × 800, clavier | Ouvrir Edit Project, modifier Name, couper la passerelle dans l’image de test, activer Save Project puis rétablir et réessayer | Vérifié, aucun défaut reproduit. Alerte, brouillon intact et révision inchangée sur 503, puis 200, +1 et focus sur Edit Project. gateway.test.ts:7–51 et artifacts/gateway-*/trace.zip, données réelles isolées. |
| Projet, 320 px, Tab et Entrée | Atteindre Edit Project, ouvrir, annuler puis revenir au bouton | Vérifié dans ui.test.ts:170–218. Contour de 2 px et contraste ≥ 4,5 au repos et au survol. |
| Action et sélection, pointeur | Conflit de sessions à 1280 × 720, passage A/B à 390 × 844, refuser puis confirmer l’abandon, resélectionner | Vérifié dans workflow.test.ts:209,285,343. Persistance après resélection, sans preuve de restauration automatique. Liens longs sans débordement à 320–1440 px, ui.test.ts:847. |
| axe-core 4.14.1 | Lire les pièces axe de results.json | 6 rapports, 0 violation et 0 contrôle incomplet. Liste vide simulée 320 et 1440, détail 1280, liaison, refus 403 simulé et succès à 320. |

La panne utilise locator.press, qui cible directement les boutons. Le retour après succès est établi aux deux tailles. La tabulation complète après erreur, le focus immédiatement après 503, axe sur cet état, la panne au pointeur, les activations répétées de bout en bout, le zoom 200 % et les annonces vocales restent à explorer. Aucune certification WCAG. Pas de changement de présentation ni de nouvelle exigence de navigation. NAS, MCP et indexeur hors des alias locaux selon [la conception](../../conception.md).


## Diagnostics et exécutions

Depuis les racines isolées, preuves sous build/validation, T désigne 031-003-7/after-tests. Compteurs historiques recoupés sur les XML, CSV, journaux de contrat et paquet, results.json, rapport HTML, 41 traces présentes et les deux archives de panne intègres sous iac-ui-5de3d9bab43b. Une réponse PATCH 503 et une 200 par taille.

| Outil et commande | Code et durée | Erreurs / avertissements | Preuve |
|---|---|---|---|
| Temurin 25.0.5.1, Gradle 9.9.4, Checkstyle 10.26.1, .\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --console plain | 0, 13 s | 0 / 0 | T/quick.log, checkstyleTest et verifyModules exécutés, checkstyleMain à jour. XML de la copie testée, 36 + 23 fichiers application et tests, 6 foundation et 3 gateway. Sous-projets sans tests propres. |
| .\gradlew.bat test --tests '*UpgradedMutationTest' puis build --console plain, PostgreSQL 17 jetable | 0 et 0, 24 puis 57 s | 0 / 0 | T/targeted.csv et full.csv, 12 ciblés inclus dans 140 succès sur 17 suites, aucun saut. :test exécuté, paquet à jour. Deux XML full-TEST de mutation, dix courses et deux scénarios supplémentaires par état. |
| OpenAPI Generator 7.28.0 sur copie uniquement, verify:api | 0, Gradle 13 s | 0 / 0 | combo5-contract.log, 40 entrées concordantes. Comparaison séparée de 35 fichiers normalisés selon [le reçu initial](../../cycles/001/task-002.md). |
| Gradle build et paquet Quarkus 3.40.2 | 0 et 0, 10 s et démarrage 2,085 s | 0 / 0 | combo5-build.log, :test à jour. combo5-package.log, index et deux ressources, arrêt confirmé. |
| Playwright 1.66.1, powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0, 35,1 s | 0 échec, avertissements non comptés | iac-ui-5de3d9bab43b/results.json et html/index.html, 41 attendus, 0 échec, 0 saut, 0 instable. Pile supprimée selon [le reçu initial](../../cycles/001/task-002.md). |
| Node 22.20.0, Vitest 4.1.12, npm --prefix web test, run check et run lint | 0 chacun, 3,21 / 1,76 / 1,54 s | 0 / 0 | 031-004-3/logs, 76 succès sur neuf fichiers, before.log code 1 pour 32 act historiques, after.log code 0 sur six flux |
| IDEA IU-263.9005.84 Project Default Git, warmup puis inspect -v2 -scope | 0 inspections Java 46,9 et 48,3 s, comparaison 1 | 0 / 56 dont 20 ciblés, 0 faible | 031-004-4/evidence.md, java-result.txt, 57/57 puis 68/68 sources Java |
| IDEA hors sources Gradle Java, même profil | 0 passages retenus | 0 / 0 relevé | coverage.csv, 38 analysés au total dont cinq reprises et un retrait distinct. tsFresh rejeté malgré 0, webRunner/tsVerified.txt Done en 20 s. Plugin PowerShell spécialisé non attesté. |
| TypeScript 5.9.3 et ESLint 10.17.0, scripts npm web sur deux copies | 0, durées comparatives inconnues | 0 / 0 | 031-004-web/compare.py, candidate.log, reference.log, seuil zéro |

### Comparaison au moment de la collecte

python -B tools/diagnostics.py --target ea3d284 sur chaque paire d’exports. Mode local, même SHA que la base, référence e9188b77c807e45a0e67c2748dfc554a3c4afab986575ac7ba800162549e6c92, candidat 96d18ea4f80c2d63487de2baf08118903fbb3fbbadab9f17db45486c36c638da. Instantanés Java stables entre java-start.txt et java-end.txt. Le suivi et le registre ont évolué ensuite. Ces JSON attestent la collecte et ne sont pas réutilisables tels quels pour une nouvelle comparaison.

| Outil, portée et SHA-256 du profil | new | worsened | unchanged | improved | resolved |
|---|---|---|---|---|---|
| IDEA Java Gradle a8c3a0f7054049e799af13d895c5bce8be7562489f4be00a258a91726a2b81bd | 6 | 0 | 50 | 0 | 2 |
| ESLint web npm scripts 54deb8f627f8703a43e95cfe9222aa197791608ec686d04359af61abed11861f | 0 | 0 | 0 | 0 | 0 |
| tsc web npm scripts e96ae433723c713cf2af2d694405af4fd0faae9e6b7222c76e83f7b59820e074 | 0 | 0 | 0 | 0 | 0 |

Aucun pending. Sur 52 avertissements initiaux, 36 hors cible et 14 ciblés inchangés. Le détail nominatif des six occurrences est dans 031-004-4/java.txt. Les deux résolutions concernent GatewayTestResource.test et LinkRace.BEFORE_LINK_LOOKUP. Les six nouveaux sont détaillés par identifiant dans les fiches. Le profil de travail avec ESLint ajouté est écarté. Pour compilation et Checkstyle, zéro erreur ou avertissement projet en sortie sur les entrées contrôlées, donc aucun nouveau, aggravé, inchangé ou amélioré. Nombre résolu inconnu faute de paire normalisée. Les contrôles IDEA nominaux complémentaires ne donnent pas de décompte historique des résolutions. Accès natifs Gradle/JNA et services auxiliaires Air distingués des diagnostics de code. Aucun écart d’anglais relevé dans les changements examinés.

## Limites, supervision et revue humaine

Les messages de partage de classes JVM et de chargement dynamique Byte Buddy concernent l’instrumentation des tests. La notification bêta OpenAPI 3.1 dans combo5-contract.log:68 caractérise le générateur et ne désigne aucun élément fautif. Ces notifications des outils sont distinctes des 32 diagnostics React sur les tests du dépôt. Les avertissements Git LF/CRLF concernent la copie Windows. Aucun changement de configuration pour les masquer.

Améliorations hors des critères de cette passe, à examiner séparément sans élargir les corrections requises.

- Le contrat OpenAPI reste compatible mais ne détaille ni 503 ni l’ETag des 412 (ActionResource:70,102,130 et ProjectResource:102). Prévoir leur documentation lors d’une évolution coordonnée du contrat. Pour les guides futurs, distinguer 403 explicite et 404 masqué.
- Le détail 403 de SecurityGateway:49 mentionne l’acteur courant, comme avant. Aucune exposition d’un tiers établie. Examiner la minimisation du message et le contenu des journaux, vérifié partiellement. Les nouveaux audits évitent le texte libre. Conserver les métriques par opération sans identifiant acteur ni clé.
- ActionService:63–70 charge les liens puis vérifie chaque projet distinct, coût estimé d’une lecture de liens et jusqu’à P lectures projet, mémoire O(L+P) pour L liens et P projets. Mesurer PATCH et rejeu à 1, 10 et 100 liens avant optimisation. Suivre SQL par mutation, p95, verrouillage, taux de 412, 503 et rejeux. Tester à terme la perte de réponse après commit.
- Lors d’une future livraison validée, inclure les fichiers non suivis, le guide et le changelog. Pour un retour arrière, garder la table additive et interrompre les écritures pendant la bascule. Aucune publication durant cet audit.



## Avis, chronologie et périmètre des missions

v031d a commencé vers 14 h 25 CET. [Registre du cycle](../../cycles/004/missions.json) contrôlé par python -B tools/workflow.py --missions avant délégations. Modèles et coûts non exposés. Lecture Git, PowerShell et Python, aucune opération produit ou Git en écriture. Les missions « vd » correspondent aux profils qa_ de même suffixe, dans des contextes neufs. Deux places disponibles, les passes locales ne valent pas avis indépendant par spécialité.

- 14 h 25–26, vdperimetre confirme les 39 chemins et les fichiers IDE à isoler, vdmetier confirme les critères et les limites de lecture statique.
- 14 h 27, vdnavigation et vdaccessibilite préparent la reprise en panne, le risque de perte de focus et de confusion entre projets. Passes locales régression, architecture, robustesse, sécurité et performance selon les profils et la grille. vdcouverture confirme les oracles C1–C3. Complément facultatif pour une panne de référence sur action liée, réessayer la même clé puis vérifier révision, audit et événement uniques.
- 14 h 28–30, vdstatique confirme le NO GO Java. Vague 5 exclue.

- vdexecution confirme build, paquet et UI sur preuves historiques. vdnavigation confirme les parcours au pointeur hors panne et la resélection explicite. Reprise de vdaccessibilite refusée faute de place, seconde passe locale sur ui.test.ts:170–218 (données simulées), gateway.test.ts et pièces axe. Panne au pointeur et double activation à vérifier en complément, sans nouvel écran. Passe locale non fonctionnelle selon [le protocole](../../cycles/004/non-fonctionnel.md). Les mesures de latence sont historiques, non reproduites.

- 14 h 30–31, vdtrace accepte le réemploi des matrices de 16 h 58 sur entrées identiques et écarte les suites Java de 14 h 54. Six alertes déjà visibles au cycle 003, nouvelles face à la base. vdgovernance ne constate aucun dépassement au vu des pièces, confirme la séparation auteur et revue et relève les limites des substitutions. Durées effectives et appels externes des autres missions non vérifiables.

- 14 h 32, vdsynthese confirme NO GO et la séparation des trois causes avant B02 sur la base du relevé transmis. Sans recompte indépendant par cet agent. Le décompte vérifié dans build/validation/031-004-3/logs/test.stdout est bien de 76 tests dans neuf fichiers.

## Conversion et vérification finale

vdplanification, 14 h 32–33 CET. Contrôle initial code 0, premier numéro libre 008. Seules les tâches en attente ont été écrites. Aucune modification de contrat ou nécessité d’exemple HTTP.

- B06 → 008, B07 → 009, B08 → 010, créées, disponibles pour fix_backend, chacune relue par qa_statique. Un auteur à la fois, première tâche 008.
- B02 → 004 réutilisée et actualisée, contrôle seul par fix_outillage après 008, 009 et 010, relecture qa_statique.

Depuis la racine, python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/031/validation/2026-12-24-1431-ea3d284/index.md --strict et python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 031 renvoient 0. Ordre 008, 009, 010 puis 004. Prochain numéro 011. Aucun conflit de profil ou de dépendance. Reprise éventuelle sous mandat distinct avec « $validation-workflow-fr story 031 UI avec corrections fiche docs/stories/031/validation/2026-12-24-1431-ea3d284/B06.md ».

Fin vers 14 h 34 CET après environ neuf minutes. Le registre, le présent index et ses quatre fiches, les trois nouveaux prompts et le prompt 004 sont les seules écritures de suivi de cet audit. Registre valide et git diff --check code 0, index Git vide, 121 entrées finales contre 113 avant les huit créations. Aucune correction, boucle, publication ou modification IDE.

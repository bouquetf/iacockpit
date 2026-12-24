# Story 031, cycle 003 - NO GO

Le 23 décembre 2026, audit de [031](../../story.md) sur story/031-gateway, racine .. HEAD et base commune bf0c614a43cf9d8b1c3c0b2c534544659f72f712 avec incrément local. Les scénarios obligatoires observés passent. Le seuil de zéro avertissement de la [stratégie](../../qualite.md) est dépassé et l'inspection est incomplète. Aucun changement de fonctionnalité, nouvelle boucle ou publication.

- Cause stable : web.project-list.react-act
- Cause stable : quality.jetbrains.missing-inspection

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | contrôle bloqué | fix_interface | intégration 026 | Revalider Vitest |
| [B02](B02.md) | P1 | contrôle bloqué | fix_outillage | inspection complète et diagnostic TypeScript | Attester Project Default et qualifier 20 alertes de modèle |

## Périmètre et fraîcheur

Comparaison à HEAD et à la base, index Git vide. État de départ dans build/validation/031-003-status.txt, 99 entrées dont 39 produit (22 modifications, un retrait et 16 ajouts). Suivi et réglages .idea hors produit conservés. Le profil de travail ajoute ESLint en WARNING. Profil versionné utilisé pour la décision.

Le contrôle python build/validation/031-003-check.py compare les 39 chemins à la copie testée 031-003-7/candidate et à la copie inspectée 031-003-4/candidate. Concordance complète. Voir 031-003-check.txt sous build/validation. Par rapport aux manifestes 031-002 et 031-002-final, seuls cinq fichiers sous src/test/java ont changé. Aucun changement de code serveur, du web, de la fixture ni des scripts de pile. Dockerfile construit avec -x test et embarque seulement quarkus-app. Réemploi des preuves de [l’édition précédente](../2026-12-23-1454-bf0c614/index.md) et du [reçu initial](../../cycles/001/task-002.md) pour ces contenus inchangés selon story-quality-fr, sans démarrage de pile ou de navigateur. Les deux traces de panne vérifiées contiennent chacune un PATCH 503 puis un 200. Les 41 traces et le rapport HTML sont présents, les six pièces axe décodées. Matrices reconduites après rapprochement des assertions, sans vérification visuelle manuelle supplémentaire.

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
| C3, compatibilité | V1.4.0__mutation_events.sql:1–8, FlywayMigrationTest, UpgradedMutationTest et comparaison des paquets bf0c614 et candidat selon reçu | Migration additive et unicité type, identité, révision. Projet, action et lien préservés. Réponse historique vérifiée en SQL, sans rejeu HTTP historique. |
| Latence exploratoire, aucun seuil de décision | GET projet, Java 25 et PostgreSQL 17, 10 préchauffages puis 3 × 100. reads.json sous tmp/iac031-dca4495cd824 et tmp/iac031-409fa5596348 du dépôt principal | p50/p95 en ms, base 5,573/24,936 · 4,697/27,411 · 4,030/26,752. Candidat 6,498/25,210 · 7,763/16,950 · 4,459/24,357. Dispersion variable, aucun gain établi. |

## Parcours Chromium

| Écran, état et saisie | Étapes et attendu | Observé et preuve |
|---|---|---|
| Projet, 320 × 800 et 1280 × 800, clavier | Ouvrir Edit Project, modifier Name, couper la passerelle dans l’image de test, activer Save Project puis rétablir et réessayer | Vérifié, aucun défaut reproduit. Alerte, brouillon intact et révision inchangée sur 503, puis 200, +1 et focus sur Edit Project. gateway.test.ts:7–51 et artifacts/gateway-*/trace.zip, données réelles isolées. |
| Projet, 320 px, Tab et Entrée | Atteindre Edit Project, ouvrir, annuler puis revenir au bouton | Vérifié dans ui.test.ts:170–198. Contour de 2 px et contraste ≥ 4,5 au repos et au survol. |
| Action et sélection, pointeur | Conflit de sessions à 1280 × 720, passage A/B à 390 × 844, refuser puis confirmer l’abandon, resélectionner | Vérifié dans workflow.test.ts:209,285,343. Persistance après resélection, sans preuve de restauration automatique. Liens longs sans débordement à 320–1440 px, ui.test.ts:847. |
| axe-core 4.14.1 | Lire les pièces axe de results.json | 6 rapports, 0 violation et 0 contrôle incomplet. Liste vide simulée 320 et 1440, détail 1280, liaison, refus 403 simulé et succès à 320. |

La panne utilise locator.press, qui cible directement les boutons. Le retour après succès est établi aux deux tailles. La tabulation complète après erreur, le focus immédiatement après 503, axe sur cet état, la panne au pointeur, les activations répétées de bout en bout, le zoom 200 % et les annonces vocales restent à explorer. Aucune certification WCAG. Pas de changement de présentation ni de nouvelle exigence de navigation. NAS, MCP et indexeur hors des alias locaux selon [la conception](../../conception.md).


## Diagnostics et exécutions

Commandes depuis la racine isolée. Journaux sous build/validation, T désigne 031-003-7/after-tests, I désigne 031-003-4. Codes et durées selon commands.txt, evidence.md et reçus. Les entrées combo5 et Chromium restent historiques. Le précédent passage Java sur base fixe ne valide pas les cinq fichiers modifiés.

| Outil, version et méthode | Résultat et durée | Erreurs / avertissements du projet | Preuve et portée |
|---|---|---|---|
| Temurin 25.0.5.1, Gradle 9.9.4, Checkstyle 10.26.1, .\gradlew.bat installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --console plain | 0, 13 s | 0 / 0 | T/quick.log, checkstyleTest et verifyModules exécutés, checkstyleMain à jour. XML de la copie testée, 36 + 23 fichiers application et tests, 6 foundation et 3 gateway. Sous-projets sans tests propres. |
| TypeScript 5.9.3 et ESLint 10.17.0, npm.cmd --prefix web run check puis lint | 0 et 0, 3 s chacun | 0 / 0 | T/check.log et lint.log, seuil zéro. Pas d’écart de langue relevé sur les ajouts contrôlés. |
| .\gradlew.bat test --tests '*UpgradedMutationTest' puis build --console plain, PostgreSQL 17 jetable | 0 et 0, 24 puis 57 s | 0 / 0 | T/targeted.csv et full.csv, 12 ciblés inclus dans 140 succès sur 17 suites, aucun saut. :test exécuté, paquet à jour. Deux XML full-TEST de mutation, dix courses et deux scénarios supplémentaires par état. |
| Vitest 4.1.12 sur Node 22.20.0, npm --prefix web run test | 0, 4,12 s | 0 / **32** | combo5-web.log:25–456, 9 fichiers et 76 succès. Six cas ProjectList concernés. **Échec qualité**. |
| OpenAPI Generator 7.28.0 sur copie uniquement, verify:api | 0, Gradle 13 s | 0 / 0 | combo5-contract.log, 40 entrées concordantes. Comparaison séparée de 35 fichiers normalisés selon reçu. |
| Gradle build et paquet Quarkus 3.40.2 | 0 et 0, 10 s et démarrage 2,085 s | 0 / 0 | combo5-build.log, :test à jour. combo5-package.log, index et deux ressources, arrêt confirmé. |
| Playwright 1.66.1, powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0, 35,1 s | 0 échec, avertissements non comptés | iac-ui-5de3d9bab43b/results.json et html/index.html, 41 attendus, 0 échec, 0 saut, 0 instable. Pile supprimée selon reçu. |
| IDEA IU-263.9005.84, JDK 25, Project Default HEAD, warmup puis inspect.bat -v2 -scope | 0 sur passages retenus, environ 15 min au total | 0 erreur, 20 WARNING et 0 faible sur 37 fichiers, total inconnu | I/coverage.csv, findings.csv, global/*.xml. Import Gradle natif, six modules. TypeScript non confirmé après 126 et 117 s, lanceur 0 rejeté. Échec B02. |

Le wrapper --version n’a pu verrouiller le cache utilisateur. Avec GRADLE_USER_HOME pointant sur I/g, code 0 et deux JVM 25 confirmées. Les avertissements d’accès natif de Gradle et JNA concernent les bibliothèques de lancement. Aucun profil modifié pour les masquer.

## Limites, supervision et revue humaine

Les messages de partage de classes JVM et de chargement dynamique Byte Buddy concernent l’instrumentation des tests. La notification bêta OpenAPI 3.1 dans combo5-contract.log:68 caractérise le générateur et ne désigne aucun élément fautif. Ces notifications des outils sont distinctes des 32 diagnostics React sur les tests du dépôt. Les avertissements Git LF/CRLF concernent la copie Windows. Aucun changement de configuration pour les masquer.

Améliorations hors des critères de cette passe, à examiner séparément sans élargir les corrections requises.

- Le contrat OpenAPI reste compatible mais ne détaille ni 503 ni l’ETag des 412 (ActionResource:70,102,130 et ProjectResource:102). Prévoir leur documentation lors d’une évolution coordonnée du contrat. Pour les guides futurs, distinguer 403 explicite et 404 masqué.
- Le détail 403 de SecurityGateway:49 mentionne l’acteur courant, comme avant. Aucune exposition d’un tiers établie. Examiner la minimisation du message et le contenu des journaux, vérifié partiellement. Les nouveaux audits évitent le texte libre. Conserver les métriques par opération sans identifiant acteur ni clé.
- ActionService:63–70 charge les liens puis vérifie chaque projet distinct, coût estimé d’une lecture de liens et jusqu’à P lectures projet, mémoire O(L+P) pour L liens et P projets. Mesurer PATCH et rejeu à 1, 10 et 100 liens avant optimisation. Suivre SQL par mutation, p95, verrouillage, taux de 412, 503 et rejeux. Tester à terme la perte de réponse après commit.
- Lors d’une future livraison validée, inclure les fichiers non suivis, le guide et le changelog. Pour un retour arrière, garder la table additive et interrompre les écritures pendant la bascule. Aucune publication durant cet audit.


## Traçabilité, diagnostics et mandats

B01 et B02 persistent depuis les deux audits précédents. Recompte de 32 avertissements act sur les mêmes entrées web et de 20 WARNING ciblés dans les XML du dernier modèle, dont 14 unused, cinq JPA et un CDI. Les 36 diagnostics hors cible sont distingués. Le modèle synchronisé ne suffit pas à démontrer de faux positifs.

- B03, [005](../../cycles/003/task-005.md), LinkRace désormais référencé directement, cinq cas conservés et une alerte levée.
- B04, [006](../../cycles/003/task-006.md), limites de révision, mise en œuvre du port et réponse texte explicite. De 26 à 31 tests ciblés, trois alertes levées.
- B05, [007](../../cycles/003/task-007.md), identifiant de schéma délimité et conservé après création uniquement. Deux alertes levées, aucune suppression après échec de création, marqueur 31 intact selon sonde. Les six résolutions sont corroborées par [004](../../cycles/003/task-004.md).

Reçu v031c, début vers 16 h 04 CET, contexte vierge distinct des auteurs. Git, PowerShell, Python et wrapper en lecture, sorties locales sous build/validation, [registre](../../cycles/003/missions.json) et présent dossier. Passes locales séquentielles faute de place pour qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation, qa_accessibilite, qa_couverture, qa_statique, qa_execution, contrôles UI sur preuves, qa_nonfunctional et qa_trace. Ces substitutions ne valent pas revue indépendante par rôle. Vague 5 exclue. Attente du créneau entre 16 h 07 et 16 h 55. Vérification du registre avant chaque lancement.

Avis indépendant v031cgovernance vers 16 h 56, défavorable au GO. Cinq fichiers conformes aux mandats et séparation des intervenants. Deux incohérences documentaires à rapprocher par le coordinateur, i031c5 apparaît après 004 dans le registre malgré sa date antérieure et les plafonds hors audit totalisent 166 minutes contre 142 annoncées. Pas de dépassement constaté selon les reçus. Coûts, modèles et appels externes non vérifiables. Tentative 2 sur 2, aucune relance automatique.

Avis indépendant v031csynthese vers 16 h 57, NO GO confirmé sur B01 et B02. C1 à C3 satisfaits dans les cas examinés. Les tests Java et le décompte IDE de 1454 sont remplacés. Vérifier humainement les alertes JPA et CDI, la fin de l’analyse TypeScript et la stabilité des assertions React.

## Conversion et vérification finale

Avis indépendant v031cplanification vers 16 h 58–59. Contrôle initial puis strict et cycle.py plan 031 réussis, codes 0, aucun conflit ni doublon. Prochain numéro libre 008. Aucune création, clôture ou exécution de tâche. Aucun exemple HTTP requis. Deux tâches P1 indépendantes, relues à terme par qa_statique.

- B01 → 003 réutilisée sans modification, fix_interface, première dans le plan. L’intégration du correctif 026 reste un prérequis externe.
- B02 → 004 réutilisée, fix_outillage. Le planificateur a actualisé son lien et les preuves attendues sur les 20 avertissements et TypeScript. Nouvelle empreinte f1304f6f4847a1f192722dc1cfc5e4e873805a7497d7bb5a98bebffc8db55c6e. Première piste indépendante de 026, obtenir une inspection complète après résolution des délais du service TypeScript.

Après mandat distinct et satisfaction des prérequis, commande de reprise possible pour le contrôle seul selon le périmètre de la fiche, `$validation-workflow-fr story 031 UI avec corrections fiche docs/stories/031/validation/2026-12-23-1658-bf0c614/B02.md`. Aucune correction autorisée par le présent audit.

Fin vers 16 h 59 CET, environ 55 minutes attente incluse. Trois missions indépendantes en contextes vierges de moins de cinq minutes chacune. Les écritures de suivi concernent cette édition, le registre et le prompt 004. Contrôle des liens locaux, état Git et empreintes produit stables, index Git vide.

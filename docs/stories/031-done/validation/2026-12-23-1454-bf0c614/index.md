# Story 031, cycle 002 - NO GO

Le 23 décembre 2026, audit de [031](../../story.md) sur story/031-gateway, racine .. HEAD et base commune bf0c614a43cf9d8b1c3c0b2c534544659f72f712 avec incrément local. Les scénarios obligatoires observés passent. Le seuil de zéro avertissement de la [stratégie](../../qualite.md) est dépassé et l'inspection est incomplète. Aucun changement de fonctionnalité, nouvelle boucle ou publication.

- Cause stable : web.project-list.react-act
- Cause stable : quality.jetbrains.missing-inspection
- Cause stable : gateway.linkrace.implicit-enum
- Cause stable : gateway.tests.constant-results
- Cause stable : gateway.upgrade.schema-flow

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | contrôle bloqué | fix_interface | intégration 026 | Revalider Vitest |
| [B02](B02.md) | P1 | contrôle bloqué | fix_outillage | modèle IDE et analyse complète | Attester Project Default et qualifier 20 alertes de modèle |
| [B03](B03.md) | P1 | à confirmer | fix_backend | inspection ciblée disponible | Vérifier la couverture de LinkRace |
| [B04](B04.md) | P1 | à confirmer | fix_backend | inspection ciblée disponible | Conserver les oracles des tests de passerelle sans résultat constant signalé |
| [B05](B05.md) | P1 | à confirmer | fix_backend | inspection ciblée disponible | Valider le cycle de vie du schéma de test |

## Périmètre et fraîcheur

Comparaison à HEAD et à la base, index Git vide. État initial complet de 25 modifications, deux suppressions et 49 non suivis. Dans le produit, 22 modifications, un retrait et 16 ajouts. Hors produit, pièces de suivi et changements locaux .idea dont suppression de db-forest-config.xml et ajout de .name. L'audit laisse ces réglages intacts.

Les 38 SHA-256 et le retrait concordent avec build/validation/031-002-final.json. Reprise des preuves de [l'édition précédente](../2026-12-23-0255-bf0c614/index.md) sur le même contenu et environnement selon story-quality-fr, sans redémarrage de pile ni modification de références. Les tableaux de conception, de couverture, de parcours et d'exécution ci-dessous reprennent les résultats applicables de ce dossier. Les preuves UI précèdent seulement l'isolation du schéma de test Java sans incidence sur l'image. Voir les [preuves de 001](../../cycles/001/task-001.md) et [002](../../cycles/001/task-002.md). Le profil IDE local ajoute ESLint en WARNING. Le nouvel export utilise le profil Git.

Recomptage dans les 17 XML Gradle, 135 succès sans omission. Les journaux combo5 confirment 40 entrées du client, le paquet et le contrôle PostgreSQL 0|31|1. Dans iac-ui-5de3d9bab43b, 41 attendus dans results.json, 41 traces présentes, six pièces axe décodées sans violation ni contrôle incomplet. Les scénarios sont vérifiés par assertions enregistrées. Aucun nouveau contrôle manuel. Pas de modification des règles ou de diagnostic linguistique relevé sur les ajouts échantillonnés.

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

Les commandes partent de la racine du candidat, ou de sa copie isolée pour combo5 (image cbff5ff6 du runner 026, deux passages sur PostgreSQL 17 fixe). Codes de sortie selon les reçus de tâche. Durées partielles de Gradle ou des suites hors préparation. Noms courts de journaux sous build/validation/.

| Outil, version et méthode | Résultat et durée | Erreurs / avertissements du projet | Preuve et portée |
|---|---|---|---|
| JDK 25.0.5.1, Gradle 9.9.4, compileJava compileTestJava verifyModules checkstyleMain checkstyleTest, Checkstyle 10.26.1 | 0, 45 s | 0 / 0 | combo5-quick.log, XML locaux antérieurs au runner, respectivement 36, 23, 6, 3 fichiers application, tests, foundation et gateway. Tests de modules dans la racine, pas de tests propres aux sous-projets. |
| TypeScript 5.9.3 et ESLint 10.17.0, npm.cmd --prefix web run check puis lint | 0, durée inconnue | 0 / 0 | combo5-quick.log, tsc --noEmit et --max-warnings 0. Dépistage linguistique sans écart relevé. |
| .\gradlew.bat build --console plain avec QUARKUS_HTTP_TEST_PORT=0 et QUARKUS_DATASOURCE_DEVSERVICES_IMAGE_NAME=postgres:17 | 0, 60 s | 0 / 0 | build/test-results/test, 17 XML, 135 succès sans omission après isolation de UpgradedMutationTest. |
| Runner Java :test puis test --rerun :verifyRunnerStage | 0 et 0, 44 et 50 s | 0 / 0 | combo5-java*.log, 12 + 12 tests ciblés sans saut par passage. Autres XML éphémères non comptés. Contrôle psql indépendant 0 schéma résiduel, marqueur 31 intact, 1 migration 1.4.0. |
| Vitest 4.1.12 sur Node 22.20.0, npm --prefix web run test | 0, 4,12 s | 0 / **32** | combo5-web.log:25–456, 9 fichiers et 76 succès. Six cas ProjectList concernés. **Échec qualité**. |
| OpenAPI Generator 7.28.0 sur copie uniquement, verify:api | 0, Gradle 13 s | 0 / 0 | combo5-contract.log, 40 entrées concordantes. Comparaison séparée de 35 fichiers normalisés selon reçu. |
| Gradle build et paquet Quarkus 3.40.2 | 0 et 0, 10 s et démarrage 2,085 s | 0 / 0 | combo5-build.log, :test à jour. combo5-package.log, index et deux ressources, arrêt confirmé. |
| Playwright 1.66.1, powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0, 35,1 s | 0 échec, avertissements non comptés | iac-ui-5de3d9bab43b/results.json et html/index.html, 41 attendus, 0 échec, 0 saut, 0 instable. Pile supprimée selon reçu. |
| IDEA 2026.3.2, JDK 25, profil Git, warmup puis inspect.bat -v2 -scope | 0, 0/0/0, 129 puis 84/25/26 s | 0 erreur, 26 WARNING, 0 faible sur 37 fichiers, total inconnu | 031-002-b02/evidence.md, coverage.csv et XML. B02 à B05, échec qualité. |

## Limites, supervision et revue humaine

Les messages de partage de classes JVM et de chargement dynamique Byte Buddy concernent l’instrumentation des tests. La notification bêta OpenAPI 3.1 dans combo5-contract.log:68 caractérise le générateur et ne désigne aucun élément fautif. Ces notifications des outils sont distinctes des 32 diagnostics React sur les tests du dépôt. Les avertissements Git LF/CRLF concernent la copie Windows. Aucun changement de configuration pour les masquer.

Améliorations hors des critères de cette passe, à examiner séparément sans élargir les corrections requises.

- Le contrat OpenAPI reste compatible mais ne détaille ni 503 ni l’ETag des 412 (ActionResource:70,102,130 et ProjectResource:102). Prévoir leur documentation lors d’une évolution coordonnée du contrat. Pour les guides futurs, distinguer 403 explicite et 404 masqué.
- Le détail 403 de SecurityGateway:49 mentionne l’acteur courant, comme avant. Aucune exposition d’un tiers établie. Examiner la minimisation du message et le contenu des journaux, vérifié partiellement. Les nouveaux audits évitent le texte libre. Conserver les métriques par opération sans identifiant acteur ni clé.
- ActionService:63–70 charge les liens puis vérifie chaque projet distinct, coût estimé d’une lecture de liens et jusqu’à P lectures projet, mémoire O(L+P) pour L liens et P projets. Mesurer PATCH et rejeu à 1, 10 et 100 liens avant optimisation. Suivre SQL par mutation, p95, verrouillage, taux de 412, 503 et rejeux. Tester à terme la perte de réponse après commit.
- Lors d’une future livraison validée, inclure les fichiers non suivis, le guide et le changelog. Pour un retour arrière, garder la table additive et interrompre les écritures pendant la bascule. Aucune publication durant cet audit.

## Traçabilité, diagnostics et mandats

B01 et B02 persistent. Aucun autre cycle antérieur. Les quatre chemins web de [003](../../cycles/002/task-003.md) sont inchangés depuis HEAD. Les avis qa_statique r031b3 et r031b4 transmis par le parent après les reçus confirment chacun NO GO. Voir [004](../../cycles/002/task-004.md). Aucune clôture. Les 32 messages act sont recomptés dans le journal historique. Pour IntelliJ, comparaison des XML de final/rest, final/gradle et fixture/rest avec findings.csv, aucune divergence sur 26 diagnostics ciblés. 36 diagnostics hors cible exclus. SHA-256 du profil final/head.xml A8C3A0F7054049E799AF13D895C5BCE8BE7562489F4BE00A258A91726A2B81BD. Les notifications JVM, dépréciations de la génération auxiliaire ideaModule, incidents Air et Full Line ne démontrent pas un défaut applicatif.

[Registre](../../cycles/002/missions.json) vérifié avant les délégations et le verdict. Avis qa_trace local, identité confirmée et limites ci-dessus. Avis indépendant qa_governance, séparation des auteurs et des relecteurs, aucun dépassement identifié dans les pièces examinées, relectures encore en attente dans les reçus au moment du contrôle. Coûts, trafic externe et isolation effective non vérifiables. Cycle 002 au plafond, aucune relance automatique.

Reçu v031b, 23 décembre vers 14 h 50 CET, audit de C1-C3 et seuils, Git, PowerShell et Python en lecture, écritures du coordinateur limitées au registre et à cette édition. Contexte vierge distinct des auteurs. Par manque de place, passes locales séquentielles qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation, qa_accessibilite, qa_couverture, qa_statique, qa_execution, vérification UI sur preuves, qa_nonfunctional et qa_trace. Ces substitutions ne constituent pas une nouvelle revue indépendante par rôle. Vague 5 exclue. Contextes vierges distincts dès libération d'une place, v031bgovernance puis v031bsynthese en lecture seule et v031bplanification pour les prompts. Modèles et coûts non relevés.

Avis indépendant qa_synthese, NO GO confirmé. Deux blocages antérieurs et ventilation des nouveaux diagnostics de B02 par cause. Vingt alertes de modèle possibles restent dans B02. B03 à B05 isolent les six autres avertissements pour caractérisation sur modèle complet. Aucun défaut de sécurité démontré par ces messages. Vérifier les groupes en série et terminer par le contrôle global B02 sans attendre sa clôture pour étudier un groupe.

## Conversion et vérification finale

Le contrôle initial proposait 005. Empreintes du [plan initial](../../cycles/002/plan.json) conservées pour 003 et 004. Contrôle strict et cycle.py plan 031 réussis, codes 0. Aucun doublon, aucune dépendance entre tâches. Ordre calculé 003, 004, 005, 006, 007, prochain numéro 008. Chaque tâche est P1 avec relecture qa_statique.

- B01 → 003 réutilisée, fix_interface, première dans le plan, bloquée par l’intégration 026.
- B02 → 004 réutilisée, fix_outillage, obtenir un modèle complet et la fin d’analyse TypeScript puis vérifier l’ensemble après les caractérisations.
- B03 → 005 créée, fix_backend, vérifier les cinq cas de course LinkRace.
- B04 → 006 créée, fix_backend, caractériser les trois résultats constants.
- B05 → 007 créée, fix_backend, vérifier la gestion du schéma jetable.

Aucun changement API, aucun exemple HTTP requis. Aucune clôture. Les nouvelles tâches peuvent commencer par la lecture des preuves. La qualification exige un modèle complet avant toute correction. Après mandat distinct, commande possible pour la première caractérisation ciblée avec prérequis satisfaits, `$validation-workflow-fr story 031 UI avec corrections fiche docs/stories/031/validation/2026-12-23-1454-bf0c614/B03.md`. Aucune exécution par cet audit.

Fin de mission vers 14 h 57 CET, environ huit minutes. Gouvernance vers 14 h 52, synthèse vers 14 h 53, planification entre 14 h 55 et 14 h 57, chacune sous cinq minutes. Contrôles Git et registre finaux, index Git vide et périmètre produit stable. Neuf nouveaux documents, six dans cette édition et trois prompts. Aucun autre changement observé hors registre.

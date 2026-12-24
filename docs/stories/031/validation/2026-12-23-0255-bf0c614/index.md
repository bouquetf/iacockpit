# Validation 031 — cycle 001 — NO GO

Les scénarios métier examinés passent. Deux contrôles indispensables empêchent l’intégration. Le correctif React signalé sur 026 n’est pas intégré au candidat et le profil d’inspection doit être vérifié sur cette racine.

- Cause stable : web.project-list.react-act
- Cause stable : quality.jetbrains.missing-inspection
- Blocage externe : oui

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | contrôle bloqué | fix_interface | intégration du correctif de la story 026 | Revalider Vitest sans avertissement |
| [B02](B02.md) | P1 | contrôle bloqué | fix_outillage | inspection ou export de la bonne racine | Attester Project Default sur le candidat |

## Cible et méthode

23 décembre 2026, audit du cycle 001 en lecture seule sur le produit. Worktree `.worktrees/031`, branche story/031-gateway, HEAD et base commune bf0c614a43cf9d8b1c3c0b2c534544659f72f712. Index Git vide. Comparaison du travail local à HEAD et à la base, 22 modifications suivies, une suppression et 16 nouveaux fichiers produit à inclure ensemble. Quinze pièces de suivi initiales non suivies. Hors cible, trois réglages .idea modifiés et .idea/.name. Aucun index de validation antérieur pour [031](../../story.md).

Les 39 chemins produit, retrait compris, correspondent au manifeste build/validation/031-002-final.json. Seul le profil local IntelliJ diffère parmi les 40 entrées. Le runner utilise le profil Git. Les rapports de build cités sont locaux et temporaires. Voir les [preuves de 001](../../cycles/001/task-001.md) et [preuves de 002](../../cycles/001/task-002.md). Réutilisation des contrôles du même contenu selon story-quality-fr, sans nouvelle pile ni mise à jour visuelle. Les preuves UI précèdent uniquement une isolation de schéma du test Java UpgradedMutationTest, étrangère aux images applicatives et web. Pas de modification produit ni de vague 5.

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
| IntelliJ Project Default, JDK 25 requis | non exécuté dans la bonne racine | inconnu / inconnu | Connecteur hors cible selon le parent, instance occupée. Export tmp/analyse/inspection031 du dépôt principal absent à 02 h 55. Modules importés selon le parent, profil local enrichi d’ESLint WARNING. Aucune dérogation de 030. **Bloqué**. |

## Limites, supervision et revue humaine

Les messages de partage de classes JVM et de chargement dynamique Byte Buddy concernent l’instrumentation des tests. La notification bêta OpenAPI 3.1 dans combo5-contract.log:68 caractérise le générateur et ne désigne aucun élément fautif. Ces notifications des outils sont distinctes des 32 diagnostics React sur les tests du dépôt. Les avertissements Git LF/CRLF concernent la copie Windows. Aucun changement de configuration pour les masquer.

Améliorations hors des critères de cette passe, à examiner séparément sans élargir les corrections requises.

- Le contrat OpenAPI reste compatible mais ne détaille ni 503 ni l’ETag des 412 (ActionResource:70,102,130 et ProjectResource:102). Prévoir leur documentation lors d’une évolution coordonnée du contrat. Pour les guides futurs, distinguer 403 explicite et 404 masqué.
- Le détail 403 de SecurityGateway:49 mentionne l’acteur courant, comme avant. Aucune exposition d’un tiers établie. Examiner la minimisation du message et le contenu des journaux, vérifié partiellement. Les nouveaux audits évitent le texte libre. Conserver les métriques par opération sans identifiant acteur ni clé.
- ActionService:63–70 charge les liens puis vérifie chaque projet distinct, coût estimé d’une lecture de liens et jusqu’à P lectures projet, mémoire O(L+P) pour L liens et P projets. Mesurer PATCH et rejeu à 1, 10 et 100 liens avant optimisation. Suivre SQL par mutation, p95, verrouillage, taux de 412, 503 et rejeux. Tester à terme la perte de réponse après commit.
- Lors d’une future livraison validée, inclure les fichiers non suivis, le guide et le changelog. Pour un retour arrière, garder la table additive et interrompre les écritures pendant la bascule. Aucune publication durant cet audit.

## Traçabilité et mandats

[Registre](../../cycles/001/missions.json) et [suivi](../../cycles/001/suivi.md). Le plan initial porte sur 001 et 002, closes avec une reprise ciblée chacune. Les documents de cadrage préexistants ont été copiés après le début du cycle selon le suivi. Aucune comparaison avec un cycle antérieur possible. qa_trace confirme l’identité des 39 chemins et les deux blocages. qa_governance ne relève aucune violation de mandat, les auteurs et relecteurs sont distincts. Coût, isolation effective et appels historiques non vérifiables.

Reçu audit0311, dès 02 h 35, budget 45 min. Contextes neufs par rôle, une place en série. Les deux rôles UI ont repris leur préparation pour la vérification. Pas de substitution. Modèles et coût non relevés. Identifiants v031 suivis du suffixe indiqué, profil qa_ du même nom sans chiffre final. Plages approximatives locales, chaque passe individuelle sous 4 min. Lecture seule Git, PowerShell, Python, sources et rapports, aucun fichier touché par les relecteurs. Le coordinateur tient le registre et le dossier de validation. Contrôle tools/workflow.py --missions avant chaque lancement.

| Plage | Missions dans l’ordre | Résultat |
|---|---|---|
| 02 h 36–38 | perimetre, metier | Carte du diff et C1–C3 établis |
| 02 h 38–46 | regression, architecture, robustesse, securite, performance, navigation, accessibilite | Compatibilité, conception, protections, mesures et préparation UI ci-dessus |
| 02 h 46–47 | couverture | Assertions PostgreSQL et manques facultatifs UI |
| 02 h 47–52 | statique, execution, navigation4, accessibilite4, nonfunctional | Diagnostics, résultats réels, parcours et seuils rapprochés |
| 02 h 52–55 | trace, governance, synthese | NO GO confirmé et registre conforme |
| 02 h 56–58 | planification | Création des seuls prompts 003 et 004 dans story/ |

## Conversion des constats

- B01 → 003, P1, fix_interface puis qa_statique. Première au plan après intégration du correctif web de la story 026.
- B02 → 004, P1, fix_outillage puis qa_statique. Peut avancer séparément dès disponibilité de l’inspection appropriée.

Deux créations, aucun réemploi et aucune dépendance entre tâches. Aucun exemple HTTP nécessaire. Les deux prérequis externes restent ouverts. Vérifications par controle.py --strict et cycle.py plan 031, ordre 003 puis 004. Les tâches terminées 001 et 002 restent inchangées. Fin de l’audit vers 02 h 58, environ 23 min. Aucun correctif, changement de branche, commit ou publication.

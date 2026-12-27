# Validation de la story 034 du 27 décembre 2026 à 14 h 16 — NO GO

**La suite Chromium échoue sur quatre comparaisons de la liste vide.** Le résumé « Local chat » ajouté sous la sélection de projet est visible. Les quatre écarts persistent à l'identique depuis le [cycle 001](../2026-12-27-1332-7fba426/index.md). La suite complète est obligatoire selon NFR-W-007 et le [plan 002](../../cycles/002/plan.json). Aucun défaut d'usage n'est démontré par la différence d'image seule.

- Cause stable : chat.ui.empty-list-snapshots
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [UI01](UI01.md) | P1 | contrôle bloqué | fix_interface | Aucune | Décider du rendu de Local chat puis valider les quatre largeurs |

**B01 résolu, tâche 002.** Avant correction, StartupTest échoue et les dix tests du dialogue sont ignorés (build/wave2/B01-before.log). LocalChatTest.java:31–34 lit désormais le port dans la préparation du test, après démarrage de LocalChatRunner sur la boucle locale et port dynamique. Le contrôle conjoint passe 11/11 puis la suite isolée passe 150/150. Le conflit distinct sur 8081 pendant une exécution concurrente est levé en isolation.

## Périmètre et traçabilité

Audit de la [story](../../story.md) entière sur ., story/034. Base, merge-base et HEAD identiques, 0745fbc9305d2218b3541423e60d4cad73174a65. Index Git sans changement. Comparaison avec HEAD, fichiers non suivis compris (build/wave2/status.txt). Onze fichiers suivis en différence effective et dix-sept nouveaux fichiers produit, tests et générés. Les conversions de fins de ligne restantes ne modifient pas le contrat. Les documents de la story sont distingués des changements exécutables. Aucun travail étranger relevé.

La [spécification](../../../../specification/specification.md), GPU-01 et LOCAL-02 de la [référence](../../../../reference/specification-cockpit-local.md), les [NFR](../../../../specification/exigences-non-fonctionnelles.md), le [protocole](../../non-fonctionnel.md) et les [contrôles](../../qualite.md) cadrent la matrice. NFR-W-001 à 005 et 007 à 009 appliquées à la sélection des preuves, au rejeu et aux limites. Pas d'évolution CI (famille C), de mutation persistante du dialogue (R1 à R3), de worker, embeddings ou NAS. Aucune exigence supplémentaire ni défaut antérieur hors périmètre constaté.

| Critère, tâche et exigences | Attendu et risque | Observé et preuve |
|---|---|---|
| C1 · 001, 002 · NFR-S-001 NFR-S-003 NFR-S-007 | Protéger la destination et les droits sans envoyer de contexte projet | SecurityGateway.requireLocalChat contrôle lecture et propriétaire local. LocalChatTest vérifie le refus 403 sans appel et ignore URL et modèle fournis. GatewayBoundaryTest, ProjectResourceTest et ActionResourceTest passent, y compris les refus de lecture. |
| C1 · 001 · contrat | Échange français local, aucun fournisseur de repli | LocalChatResource.send, client généré sendLocalChat et build/product-contract.json concordent sur POST /api/v1/local-chat. Réponses 200, 400, 403, 503. Rejet du blanc et de 4097 caractères. Configuration Compose locale, requête unique sans proxy ni redirection. Modèle observé ai/qwen3-coder:latest. |
| C2 · 001, 002 · NFR-R-004 NFR-R-005 | Arrêt, délai, reprise et maintien de la consultation | LocalChatTest vérifie coupure, redirection, panne, délai et réponse invalide, puis GET projets et nouvel envoi. Arrêt réel du runner, 503 en 24 ms, GET 200, brouillon conservé et zéro sortie navigateur (build/chat-browser-down.log). |
| C3 · 001, 002 · NFR-S-002 NFR-S-004 NFR-S-006 | Mesurer sans contenu privé, y compris en concurrence | [Recette isolée](../../cycles/001/suivi.md), build/cpu-chat.txt et build/chat-browser-real.log. llama.cpp CPU, modèle 455c4d7cd4fd, pic global cgroup 33 530 417 152 octets cache inclus. Dix succès API dont trois paires, 1 571 à 3 490 ms. Chromium 200 en 1 417 ms. Statut et durée seuls dans le journal applicatif du dialogue. Absence de sentinelle après succès et panne rapportée au suivi. |
| C1–C3 · 001 à 003 · NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | Erreurs nouvelles interdites, frontières, simplicité et tests de régression | Diagnostics ci-dessous, verifyModules exécuté. B01 reproduit puis couvert par les deux classes existantes et la suite complète. Régression visuelle UI01 toujours détectée. |

Le seul changement entre les deux bases concerne .iaflow/workflow.lock. Les 28 empreintes produit de build/wave2/a2.json diffèrent de v2.json uniquement sur LocalChatRunner.java et LocalChatTest.java. Les relevés r2, a3, r3 et v2 concordent intégralement avec le disque. Réutilisation de la recette CPU et des tests web sur ce périmètre inchangé. Pas de nouvelle mesure réelle dans ce cycle. JRE 25, PostgreSQL 17 et modèle sur réseau none, données synthétiques. À froid, 503 après 120 383 ms, préchauffage direct en 152 719 ms. La réussite sur ce poste suppose un modèle en mémoire. Aucun seuil de latence fixé. Ni GPU, ni mémoire par requête, ni sonde à froid Compose Desktop qualifiés. Surveiller les 503, les durées et la mémoire au redémarrage. Documenter le préchauffage et le dépannage lors de la livraison.

## Revue de conception

- SOLID. LocalChat garde le brouillon, LocalChatResource traite HTTP, SecurityGateway décide les droits, ModelRunner encapsule le protocole. Client à opération unique, contrat éprouvé avec un serveur substitué. Changement de modèle par configuration. La ressource dépend de l'adaptateur concret sans introduire de dépendance inverse dans foundation ou gateway.
- DRY. Le formulaire borne la saisie à 4096 pour guider l'utilisateur. Le serveur décide de la validité. Le client partage les DTO OpenAPI.
- KISS et YAGNI. Un envoi, 512 jetons, délai borné, aucune persistance ou abstraction multifournisseur. Le client est fermé à la destruction. La réponse JSON est matérialisée avant vérification des 32 768 caractères. Surveiller la mémoire, aucun dépassement observé.
- Code, tests et commentaires en anglais, chaînes de dialogue françaises comme données. Aucune migration. Dépendance Quarkus REST Client Jackson et paramètres Compose cohérents avec l'adaptateur. La désactivation du dialogue laisse les lectures disponibles.

## Diagnostics et commandes

Politique errors-v1 du cycle 002. Les rapports du cycle 001 ont donné wait sur la nouvelle cible, quatre paires périmées, référence locale e3d39b00b8d1ed0b84fb0dff5af199807f4a79aab24ed6a8ec240363aca1dee3. Nouvelle collecte sur archive Git 0745fbc dans build/wave2/base et candidat sur disque. Un premier essai hors ligne a rencontré le verrou du cache Gradle, code 1, puis a réussi avec accès au cache. Nouvelle mesure après évolution du registre et du suivi. Empreintes avant et après identiques (build/wave2/snapshot2.json et snapshot3.json), hors rédaction ultérieure du dossier.

- Référence 4f3b0bad52d583979c7b80eae70ab30255b73783f898cefbbe9a7023ac3ea45a
- Candidat 77e1f8a8cef4100e48a984c1a093708a39dc5805460edf58f41a4ea6e0e4f517

| Outil, profil et portée | Commande depuis la racine de chaque copie | Codes base/candidat | Erreurs et alertes des deux côtés | Preuves |
|---|---|---|---|---|
| Temurin javac 25.0.5.1 -Xlint:all, tous modules | gradlew.bat --offline compileJava --rerun compileTestJava --rerun checkstyleMain --rerun checkstyleTest --rerun --continue --warning-mode all --max-workers=2 | 0/0 | 0 et 0 | build/wave2/refresh-{reference,candidate}.log |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml | même commande | 0/0 | 0 et 0 | build/reports/checkstyle/{main,test}.xml et main des deux sous-modules de chaque copie |
| TypeScript 5.9.3 tsconfig.json | npm.cmd --prefix web run check | 0/0 | 0 et 0 | build/wave2/refresh-check-*.log |
| ESLint 10.17.0 eslint.config.js | npm.cmd --prefix web run lint | 0/0 | 0 et 0 | build/wave2/refresh-lint-*.log |
| IntelliJ Project_Default | facultatif, pas d'export vérifié | inconnu | inconnu y compris faibles | non mesuré |

Python, tools/validation_summary.py --target 0745fbc --policy errors-v1 avec quatre paires --reports build/wave2/OUTIL-reference.json build/wave2/OUTIL-candidate.json pour javac, checkstyle, typescript, eslint. Profils SHA-256 des fichiers de configuration normalisés LF, pour javac préambule de build.gradle.kts avant dependencies. Code 0, pass, quatre comparaisons, zéro attente et aucune erreur nouvelle ou aggravée (build/wave2/summary.json). Les notifications JVM sur l'accès natif de Gradle et le partage de classes sont externes.

- npm.cmd --prefix web test, code 0, Vitest 4.1.12, 90/90, 11 fichiers (build/audit-web.log). Tests de sonde 10/10 (build/vitest-probe.log).
- Gradle 9.9.4 JDK 25, gradlew.bat test --tests "*StartupTest" --tests "*LocalChat*" puis gradlew.bat build --continue --warning-mode all en isolation, codes 0 sur les passages retenus. build/wave2/B01-after.log, isolated.log et 18 XML de build/test-results/test. 150 tests, zéro échec, erreur ou ignoré. 3 tâches exécutées dont buildWeb, test et verifyModules, 23 à jour dont quarkusBuild. Conflit de port intermédiaire conservé dans build/wave2/port-conflict.xml.

## Navigation et accessibilité

Une exécution isolée du cycle 002, powershell.exe -NoProfile -File build/validate-ui.ps1, code 1 (build/wave2/ui.log). Copie du script web/scripts adaptée à son emplacement et à la surcharge réseau privée 10.232.34.0/28. Pile retirée selon le journal. Aucun renouvellement visuel. Playwright 1.66.1, Chromium, 41 succès, 4 échecs, 0 ignoré, 0 instable. build/validation/iac-ui-4f7844a2164c contient results.json, html/index.html et 45 traces. Les douze PNG expected, actual et diff sont identiques octet pour octet à ceux du cycle 001. La revue build/wave2/revue.html utilise ces anciennes images équivalentes.

| Critère, tâche et exigences | Écran et manipulation | Attendu, constat et preuve |
|---|---|---|
| C1–C2 · 001 · NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | Bureau 1280×720, clavier, API simulée | local-chat.test.ts passe. Entrée sur le résumé ciblé puis Tab atteint le champ nommé, contour visible, puis Send message. Focus sur la commande après refus et succès. Accès initial par Tab depuis le haut non attesté sur ce résumé. |
| C1–C2 · 001 · NFR-A-004 NFR-E-005 NFR-E-006 | Attente, double Entrée, refus, panne puis succès | Une requête pendant l'attente, projet éditable, alertes textuelles 403/503, brouillon conservé puis vidé au succès, balisage rendu littéral et zéro origine externe. |
| C1–C2 · 001 · NFR-A-005 NFR-A-011 | Texte normal ≥ 4,5:1 et aucune nouvelle violation | Dix pièces axe décodées, zéro violation ou règle incomplète. Contraste contrôlé sur les états vide, attente, refus et succès. Même style d'alerte pour la panne. |
| C2 · 001, 003 · NFR-E-001 NFR-E-007 NFR-Q-009 | Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Largeur vérifiée. Échec P1 de toHaveScreenshot, 347 pixels par image. À 320 px, résumé visible sous l'invitation à sélectionner un projet. Voir UI01. |
| C2 · 001 · NFR-S-003 NFR-R-005 | Sessions, clavier et pointeur, stockage réel de test | workflow.test.ts et ui.test.ts passent sur changement de projet, brouillons séparés, conflit et persistance. Contrôle distinct des droits Java. |

Exploratoires selon W4–W5, zoom 200 %, tactile, autres moteurs, dialogue au pointeur sur petit écran et annonces vocales non qualifiés. Aucune certification WCAG.

## Gouvernance et suites

Avis qa_trace en passe locale. B01 confirmé résolu sur le candidat, UI01 reproduit et unique blocage. Pas de preuve Jenkins ou de promotion. Avis qa_governance en passe locale. Registre [missions](../../cycles/002/missions.json) valide par python -B tools/workflow.py --missions docs/stories/034/cycles/002/missions.json, code 0. Auteurs a2 et a3 distincts de r2 et r3. Écarts produit limités aux deux fichiers de tests du mandat a2, aucune référence visuelle modifiée. Mission v2 story_validation de 14 h 07 à 14 h 16, plafond 25 minutes, coût indisponible. Git diff --check code 0, état identique avant rédaction. Écritures limitées à l'audit et aux sorties de contrôle. Aucun correctif, nouveau cycle ou envoi.

Contexte de validation distinct de la réalisation. Faute de créneaux, passes locales selon les TOML qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation, qa_accessibilite, qa_couverture, qa_statique, qa_execution, qa_nonfunctional, qa_trace, qa_governance, qa_synthese et qa_planification. Ces avis ne sont pas indépendants entre eux. Demander une contre-revue au parent et la décision humaine sur le rendu.

## Conversion des constats

Réemploi UI01 → 003, P1, fix_interface puis qa_navigation. Aucune création ni dépendance. Première et seule tâche ouverte 003. Revue possible immédiatement. Toute modification des références exige une autorisation explicite. Aucun travail à recréer pour B01 → 002.

# Validation de la story 034 du 27 décembre 2026 à 14 h 39 - GO avec réserves

**Les trois critères sont satisfaits pour un modèle préchargé et chaud.** Le dialogue en français fonctionne sans Internet. L'arrêt du moteur conserve le brouillon et l'accès aux projets. Les 45 parcours Chromium passent, dont les quatre comparaisons approuvées. La réserve d'exploitation concerne le délai de chargement à froid sur CPU. Aucun seuil de démarrage n'est exigé. Aucun défaut restant ni contrôle obligatoire en attente.

## Périmètre et méthode

[Story](../../story.md) complète, tâches 001 à 003, [plan 003](../../cycles/003/plan.json), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification](../../../../specification/specification.md), [GPU-01 et LOCAL-02](../../../../reference/specification-cockpit-local.md) et [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md). Audit local UI sans correction sur ., branche story/034. Base, merge-base et HEAD identiques, 0745fbc9305d2218b3541423e60d4cad73174a65. Aucun changement indexé. Diff effectif de 15 fichiers suivis et 17 nouveaux fichiers hors dossier documentaire. Les autres entrées du client généré correspondent aux fins de ligne. Voir build/wave3/initial.txt et v3.json. Aucun changement étranger détecté.

La référence de conception 7fba426 diffère de la base uniquement sur .iaflow/workflow.lock. Entre build/wave2/a2.json et v2.json seuls deux tests Java changent. Les 28 empreintes v2 sont conservées dans build/wave3/v3.json. Les 32 empreintes actuelles concordent avec le disque, qa_trace.json et qa_governance.json. Les quatre ajouts à cet inventaire sont les PNG. Les diagnostics sont renouvelés sur l'ensemble, les tests et la recette antérieurs conservés pour les entrées inchangées.

## Matrice métier et non fonctionnelle

| Critère, tâches et exigences | Attendu et risque | Observation et preuve |
|---|---|---|
| C1 · 001, 002 · NFR-S-001 NFR-S-003 NFR-S-007 | Restreindre le dialogue au propriétaire autorisé, sans contexte projet ni autre destination | SecurityGateway.requireLocalChat contrôle lecture et identité. LocalChatTest vérifie 403 sans appel, ignore les destinations et modèles entrants, exige une seule requête locale et no-store. GatewayBoundaryTest, ProjectResourceTest et ActionResourceTest couvrent les frontières et refus de lecture. |
| C1 · 001 · GPU-01 | Échange français local avec le modèle identifié | POST /api/v1/local-chat, sendLocalChat, client généré et build/product-contract.json concordent sur 200, 400, 403, 503. Entrée vide ou 4097 caractères refusée. Réponse réelle ai/qwen3-coder:latest en français via Chromium hors ligne. |
| C2 · 001, 002 · LOCAL-02 NFR-R-004 NFR-R-005 | Arrêt explicite sans repli et reprise possible | LocalChatTest simule panne, coupure, redirection, réponse invalide et délai, compte un appel puis vérifie GET projets et nouvel envoi. Arrêt réel du runner, 503 en 24 ms, brouillon conservé, GET 200, aucune sortie du navigateur (build/chat-browser-down.log). |
| C3 · 001, 002 · NFR-S-002 NFR-S-004 NFR-S-006 | Mesurer sans contenu privé, y compris deux appels simultanés | LocalChatResource journalise opération, statut et durée. [Suivi de recette](../../cycles/001/suivi.md), build/cpu-chat.txt et build/chat-browser-real.log détaillés ci-dessous. Tests de sonde couvrant rotation des journaux, absence de preuve et détection du marqueur. |
| C1-C3 · 001 à 003 · NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | Prévenir les erreurs et les régressions | Comparaison complète ci-dessous, frontières verifyModules contrôlées, B01 et UI01 vérifiés avant et après. |

La recette préexistante utilise un paquet Quarkus sous Temurin 25, PostgreSQL 17 jetable, réseau none partagé par les seuls conteneurs de test, données synthétiques, modèle 455c4d7cd4fd. Dix réponses API correctes à chaud dont trois paires, 1 571 à 3 490 ms. Chromium 200 en 1 417 ms, zéro sortie. Le suivi du cycle 001 consigne llama.cpp sur CPU, 8 CPU, mémoire portée de 23 à 38 Gio, pic cgroup global de 33 530 417 152 octets cache inclus et absence de sentinelle après succès et panne. Ces derniers constats sont documentaires. Les journaux de latence ne permettent pas de recalculer la mémoire, de la ventiler par demande ou de répéter la recherche de sentinelle.

À la demande de qa_trace, le parent a renouvelé ces preuves sur le paquet local monté en lecture seule et une pile jetable hors ligne, PostgreSQL 17, JRE 25, runner à 8 CPU et 38 Gio, modèles en lecture seule. Première collecte python -B build/wave3/cpu.py interrompue après les quatre succès par docker top sans colonne PID, code 1, pile retirée. Seconde collecte python -B build/wave3/cpu-verified.py et suivi indépendant python -B build/wave3/witness.py, codes 0. Dans build/wave3/cpu-verified.log entre 13 h 37 et 13 h 39 UTC, réseau none, préchauffage de 111 573 ms puis quatre réponses attendues via la passerelle, 1 805, 1 299, 1 402 et 419 ms, dont la paire centrale simultanée. Backend CPU chargé, tampon CPU_Mapped de 16 733,28 Mio et pic global du cgroup moteur de 33 514 242 048 octets, cache inclus. Après arrêt, 503 en 16 ms, GET projets 200. build/wave3/witness.log confirme quatre 200 et un 503 côté application et la présence du tampon CPU côté moteur. Aucun marqueur synthétique dans les deux flux, codes de lecture 0. Retrait des trois conteneurs vérifié. Avis qa_trace sur UI01 favorable. La passe locale confirme que ces nouvelles mesures répondent à la demande de traçabilité.

À froid, 503 après 120 383 ms, puis préchauffage direct en 152 719 ms. Prévoir dans le guide de livraison la mise en mémoire préalable et le dépannage. Surveiller durée, mémoire et fréquence des 503 après redémarrage. Pas de qualification GPU ni de la sonde à froid sur Docker Desktop. La mesure porte sur le moteur isolé.

## Conception et diagnostics

SOLID. La ressource REST valide et traduit les statuts, la passerelle arbitre, ModelRunner encapsule le client et LocalChat l'état d'affichage. Le contrat Client se limite à complete et close. Le double HTTP remplace le moteur pour tester erreurs et concurrence. Une évolution du protocole reste localisée à l'adaptateur sans dépendance de la passerelle au moteur. DRY. La borne du champ aide la saisie, le serveur reste autoritaire et le client dérive du schéma. KISS et YAGNI. Un seul envoi, réponse bornée, pas de redirection, de proxy, d'historique persistant ou de sélection dynamique du fournisseur. Les erreurs du moteur restent privées. Code et tests en anglais hors données de dialogue en français.

Politique errors-v1. Les quatre paires du cycle 002 donnent wait, code 2, sur ce nouveau candidat. Jeton local 2b8d1f0693939deda8d01d518e60fc7e7b158d6c8eea3bb32b1377d6d156d203. Nouvelle collecte dans build/wave3 après décision et nouvelles preuves du cycle 003. Les empreintes de snapshot1.json à snapshot4.json sont stables avant publication du présent document.

- Base 4f3b0bad52d583979c7b80eae70ab30255b73783f898cefbbe9a7023ac3ea45a
- Candidat eca5867041621f605dd8abd60b6929090ff294874fab2a16d4d8f691cf3b79a8

| Outil et profil | Commande depuis la racine des copies build/wave2/base et courante | Codes | Erreurs et avertissements de chaque copie | Preuves |
|---|---|---|---|---|
| Temurin javac 25.0.5.1, tous modules | gradlew.bat --offline compileJava --rerun compileTestJava --rerun checkstyleMain --rerun checkstyleTest --rerun --continue --warning-mode all --max-workers=2 | 0/0 | 0 et 0 | build/wave3/retry-*.log |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml | même commande | 0/0 | 0 et 0 | quatre XML par copie sous build/reports/checkstyle et sous-modules, 68 puis 73 fichiers |
| TypeScript 5.9.3 tsconfig.json | npm.cmd --prefix web run check | 0/0 | 0 et 0 | build/wave3/check-*.log |
| ESLint 10.17.0 eslint.config.js | npm.cmd --prefix web run lint | 0/0 | 0 et 0 | build/wave3/lint-*.log |
| IntelliJ Project_Default | facultatif, export non vérifié | inconnu | inconnu y compris faibles | non mesuré |

Premier accès au verrou du cache Gradle refusé, code 1 des deux côtés. Reprise hors ligne autorisée, avertissement externe de chargement natif Gradle. Profils SHA-256 normalisés LF vérifiés des deux côtés, pour javac en-tête de build.gradle.kts avant dependencies. python -B tools/validation_summary.py --target 0745fbc --policy errors-v1 avec --reports build/wave3/OUTIL-reference.json build/wave3/OUTIL-candidate.json pour javac, checkstyle, typescript, eslint dans cet ordre. Code 0, pass, quatre comparaisons sans réemploi, aucune attente, aucune erreur nouvelle ou aggravée, build/wave3/summary.json.

- B01, tâche 002 résolue. StartupTest échouait avant le démarrage du faux serveur. LocalChatTest.java:31-34 lit désormais le port dans la préparation du test. gradlew.bat test --tests "*StartupTest" --tests "*LocalChat*" passe 11/11, code 0, build/wave2/B01-before.log et B01-after.log.
- Gradle 9.9.4 JDK 25, gradlew.bat build --continue --warning-mode all en isolation, code 0. build/wave2/isolated.log, 18 XML de build/test-results/test vérifiés, 150 réussites sans erreur ni omission. buildWeb, test et verifyModules exécutés, 23 tâches à jour dont quarkusBuild.
- npm.cmd --prefix web test, Vitest 4.1.12, code 0, 90/90 dans 11 fichiers (build/audit-web.log). Tests ciblés des sondes 10/10 (build/vitest-probe.log).

## Navigation et accessibilité

UI01, tâche 003 résolue. [Cycle 002](../2026-12-27-1416-0745fbc/index.md) à 41/45, 347 pixels modifiés sur chaque image. Les quatre SHA-256 de build/wave3/UI01-hashes.json concordent avec les PNG sur disque et les huit images actual des cycles 001 et 002. Approbation et revue distincte r3 consignées au [reçu](../../cycles/003/task-003.md). Assertions inchangées.

powershell.exe -NoProfile -File build/validate-ui.ps1, copie adaptée au sous-réseau dédié, sans renouvellement visuel, code 0. Playwright 1.66.1, Chromium 45/45 en 42,3 s, aucun échec, ignoré ou instable. Pile retirée selon build/wave3/ui.log. Rapport build/validation/iac-ui-c5c3c9964c07/results.json, html/index.html et 45 traces. Aucune seconde pile lancée.

| Critère, tâches et exigences | Écran et action | Attendu et vérifié |
|---|---|---|
| C1-C2 · 001, 003 · NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | Liste vide simulée, clavier, 320, 390, 768 et 1440 × 800 | node build/wave3/mobile.cjs, code 0. Deux Tab depuis le chargement, Entrée sur Local chat, Tab vers Message to the local model puis Send message. Après 503 focus sur le bouton, brouillon présent, champs de 240, 310, 656 et 705 px sans débordement (mobile.log et open-*.png). |
| C1-C2 · 001 · NFR-A-004 NFR-E-005 NFR-E-006 | Bureau 1280 × 720, clavier et API simulée | local-chat.test.ts confirme contour du champ, attente et double Entrée limitée à un envoi, projet éditable, alertes textuelles 403 et 503, saisie préservée puis vidée au succès, focus conservé et texte littéral. |
| C1-C2 · 001 · NFR-A-005 NFR-A-011 | Contraste normal minimal 4,5 pour 1 et axe | Dix pièces axe décodées, aucune violation ou règle incomplète. Dialogue vide, attente, refus et succès contrôlés. Même style d'alerte en panne. |
| C2 · 003 · NFR-E-007 NFR-Q-009 | Liste vide simulée, 320 × 800, 390 × 844, 768 × 1024, 1440 × 900 | Quatre comparaisons toHaveScreenshot conformes avec Local chat visible sous la sélection. |
| C2 · 001 · NFR-S-003 NFR-R-005 | Projets et actions, clavier et pointeur, stockage réel de test | workflow.test.ts et ui.test.ts passent sur sélection, édition, brouillons distincts, conflits et persistance. |

Zoom 200 %, tactile, autres moteurs, lecteur d'écran et inventaire de vulnérabilités non qualifiés. Explorations recommandées hors critères, aucune certification WCAG.

## Traçabilité, gouvernance et suites

NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009 appliquées aux trois tâches. Correspondance manuelle ci-dessus car python -B tools/workflow.py --story 034 signale une story historique sans cartographie, code 0. Aucun nouveau seuil ou défaut antérieur hors périmètre. Famille CI exclue de cet audit local, R1-R3 sans objet pour le dialogue sans écriture persistante. Embeddings, worker et NAS hors lot.

Mission v3 ouverte à 14 h 27, synthèse à 14 h 39, plafond 25 minutes, coût indisponible. Passes locales selon les TOML qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation, qa_accessibilite, qa_couverture, qa_statique, qa_execution, qa_nonfunctional, qa_trace, qa_governance et qa_synthese. Le mandat exclut la sous-délégation. Ces passes ne sont pas indépendantes entre elles. Le parent coordonne les contre-revues séparées.

Avis qa_governance transmis au parent favorable. python -B tools/workflow.py --missions docs/stories/034/cycles/003/missions.json, code 0. Mandats a3 et r3 distincts. La mention « cycle 002 » du reçu 003 est une coquille signalée au coordinateur, les chemins, dates et rapports correspondent au cycle 003. git diff --check code 0 et état Git stable avant rédaction. Écritures de v3 limitées à cet index et aux sorties de contrôle. Aucun changement produit, publication ou qualification Jenkins.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucune fiche à convertir. B01 correspond à 002 et UI01 à 003, toutes deux closes sans récidive. Aucune nouvelle tâche, dépendance ou reprise à exécuter.

La contre-revue qa_trace confirme aussi C3 après lecture des journaux CPU et témoin, concordance des classes du JAR et des 32 empreintes. Contrôle strict par python -B .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index avec --strict, code 0, ordre vide. 004 est le prochain numéro libre. Les liens relatifs sont valides et seul cet index apparaît en plus dans l’état Git de la mission.

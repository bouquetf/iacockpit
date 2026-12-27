# Validation de la story 034 du 27 décembre 2026 à 13 h 32 — NO GO

Deux suites obligatoires échouent. W7 et le [plan](../../cycles/001/plan.json) imposent une validation complète avant intégration. Le second échec requiert une décision visuelle, sans conclure à un défaut d'usage.

- Cause stable : chat.test.required-port
- Cause stable : chat.ui.empty-list-snapshots

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | à corriger | fix_backend | Aucune | Isoler le port de test du runner |
| [UI01](UI01.md) | P1 | contrôle bloqué | fix_interface | Aucune | Faire valider le rendu de Local chat sur la liste vide |

## Périmètre et preuves

Branche story/034, racine ., base fournie = merge-base = HEAD 7fba4269527ac24a3320c2a5803f69e3cb930b2f. Index Git vide de modifications. Aucun audit précédent. Candidat local, nouveaux fichiers inclus. Voir build/audit034-before.txt et build/audit034-diff.txt. Les conversions LF/CRLF annoncées sur le client généré ne sont pas des modifications métier. Aucun changement étranger identifié. Première passe, sans correction ni publication.

La [story](../../story.md), sa tâche 001 terminée, le [protocole](../../non-fonctionnel.md), les [contrôles](../../qualite.md), la [spécification](../../../../specification/specification.md), GPU-01 et LOCAL-02 de la [référence](../../../../reference/specification-cockpit-local.md) cadrent les observations. Les [NFR](../../../../specification/exigences-non-fonctionnelles.md) ci-dessous concernent tous 001. W1–W5 et W7–W9 appliqués au périmètre et aux preuves. Pas de modification CI (C), d'écriture persistante du dialogue (R1–R3), de worker, embeddings ou NAS. Les mesures n'imposent aucun seuil de latence.

| Critère et exigences | Attendu et risque | Observé et preuve |
|---|---|---|
| C1 · NFR-S-001 NFR-S-003 NFR-S-007 | Acteur autorisé, pas de destination client ni fuite interprojet | SecurityGateway.requireLocalChat contrôle lecture et propriétaire local. Aucun projet transmis au modèle. LocalChatTest prévoit refus 403 sans appel, destination imposée, redirection refusée. Test ciblé antérieur réussi (build/test2.log), confirmation complète bloquée par B01, dont la non-régression des droits entre projets. |
| C1 · contrat | POST message français de 1 à 4096 caractères non blancs, réponse avec modèle | Comparaison en lecture seule build/product-contract.json, LocalChatResource.send et LocalChatResourceApi.sendLocalChat. Codes 200, 400, 403, 503. Modèle observé ai/qwen3-coder:latest. Pas de régénération. |
| C2 · NFR-R-004 NFR-R-005 | Arrêt, délai, reprise sans repli. Maintien des lectures | 503 réel en 24 ms, GET projets 200, brouillon conservé, zéro sortie du navigateur (build/chat-browser-down.log). LocalChatRunner simule coupure, erreur, délai, redirection et résultat incomplet puis nouvel envoi. Revalidation Java bloquée. |
| C3 · NFR-S-002 NFR-S-004 NFR-S-006 | Temps, mémoire, backend sous concurrence et absence de contenu sensible | [Recette CPU isolée](../../cycles/001/suivi.md), build/cpu-chat.txt et build/chat-browser-real.log. llama.cpp CPU, modèle 455c4d7cd4fd, pic global cgroup 33 530 417 152 octets cache inclus. Dix réponses API dont trois paires, 1 571 à 3 490 ms, Chromium 200 en 1 417 ms. Statut et durée seuls journalisés. Recherche de marqueur négative rapportée sur succès et panne. |
| C1–C3 · NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | Aucune erreur nouvelle, frontières, simplicité, régression automatisée | Diagnostics conformes, verifyModules exécuté. Revue ci-dessous. La suite intégrale échoue, exiger un test de régression pour toute correction. |

Limites de la recette antérieure, distincte de la suite UI de cet audit. Quarkus JRE 25, PostgreSQL 17 et modèle hors Internet sur réseau none, données synthétiques. À froid 503 après 120 383 ms, préchauffage direct en 152 719 ms. La réussite suppose un modèle en mémoire sur ce poste. Ni mémoire par requête ni GPU démontrés. Les logs expurgés et le suivi ne constituent pas une attestation du paquet Compose Desktop ou de la sonde à froid. Aucun accès au runner partagé. Surveiller les 503, les durées et la mémoire au redémarrage. Documenter préchauffage et dépannage à la livraison.

## Revue de conception

- SOLID. LocalChat gère l'état de saisie, LocalChatResource le contrat, SecurityGateway les droits, ModelRunner le protocole. Client à opération unique substituable par serveur local de test. L'extension du modèle passe par configuration. La ressource dépend de l'adaptateur concret sans introduire de dépendance inverse dans foundation ou gateway.
- DRY. La limite 4096 côté formulaire aide la saisie. Le serveur reste autorité. La génération OpenAPI partage les DTO. Vérifier la concordance lors d'une évolution.
- KISS et YAGNI. Aucun stockage du dialogue ni mécanisme multifournisseur. Une requête par envoi, 512 jetons, délai borné et fermeture du client. L'objet JSON est matérialisé avant le contrôle des 32 768 caractères. Aucun dépassement observé. La ressource de test limitée à une classe ne fournit pas le port aux autres démarrages (B01).
- Code, tests et commentaires relus en anglais, données de dialogue en français. Aucune migration. La désactivation de l'adaptateur est indépendante des lectures.

## Diagnostics et commandes

Plan 001 errors-v1. Référence git archive 7fba426 extraite dans build/ref034. Empreinte de référence 636881202dca2e56c6a97dae4642e40a1d65dece8972aa595e619665c306fcaa. Candidat avant publication locale 0cfebbc942d59d1e7a4c40d76e75a50436684c3ce188aeb3c3ce405492cdbef7, stable entre relevés. Même commit pour les deux. Les documents d'audit changent ensuite l'empreinte globale.

| Outil, profil et portée | Commande depuis la racine de chaque copie | Codes base/candidat | Erreurs et alertes des deux côtés | Preuves sous build |
|---|---|---|---|---|
| javac Temurin 25.0.5.1 -Xlint:all, tous modules | gradlew.bat compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all --max-workers=2, avec --rerun par tâche côté candidat | 0/0 | 0 et 0 | audit-ref.log, audit-candidate.log |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml | même commande | 0/0 | 0 et 0 | reports/checkstyle/{main,test}.xml et main des deux sous-modules |
| TypeScript 5.9.3 tsconfig.json | npm.cmd --prefix web run check | 0/0 | 0 et 0 | audit-check.log, audit-ref-check.log |
| ESLint 10.17.0 eslint.config.js | npm.cmd --prefix web run lint | 0/0 | 0 et 0 | audit-lint.log, audit-ref-lint.log |
| IntelliJ Project_Default | facultatif, pas d'export vérifié | inconnu | inconnu y compris faibles | non mesuré |

Python 3.13.7, tools/validation_summary.py --target 7fba426 --policy errors-v1 avec quatre paires --reports build/audit-OUTIL-reference.json build/audit-OUTIL-candidate.json pour javac, checkstyle, typescript, eslint. Code 0, pass, 4 appels, zéro attente, zéro erreur nouvelle ou aggravée (build/audit-summary.json). Les avertissements d'accès natif Gradle et de partage de classes JVM concernent l'environnement.

- Node 24.22.1, npm.cmd --prefix web test, code 0, Vitest 4.1.12, 90/90, 11 fichiers (build/audit-web.log).
- Gradle 9.9.4 JDK 25, gradlew.bat build --continue --warning-mode all --max-workers=3, code 1. 150 tests dont 31 réussis, 1 échec et 118 ignorés incluant les 10 LocalChatTest. build/audit-gradle.log et build/test-results/test/TEST-org.jaalon.iacockpit.StartupTest.xml:20. Paquet à jour selon Gradle, buildWeb exécuté (Vite 7.3.8). Le succès ciblé antérieur et le packaging ne valident pas la suite.

## Navigation et accessibilité

Une exécution de powershell.exe -NoProfile -File build/validate-ui.ps1, code 1. Copie du script web/scripts ajustée pour son emplacement et le fichier build/network.yaml, réseau dédié libre 10.232.34.0/28. IACOCKPIT_CHAT_ENABLED=false pour éviter le runner partagé. Pile jetable arrêtée et retirée selon build/audit-ui.log. Playwright 1.66.1, Chromium, 41/45, aucun ignoré ni instable. Preuves dans build/validation/iac-ui-423f351058dc/ avec results.json, html/index.html et artifacts/*/trace.zip.

| Critère et NFR | État et mode | Attendu, observation et preuve |
|---|---|---|
| C1–C2 · NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | Bureau 1280×720, clavier, API simulée | local-chat.test.ts passe. Entrée sur résumé ciblé puis Tab vers champ nommé avec contour, Tab vers Send message, focus maintenu après refus et succès. Accès initial par Tab depuis le haut non attesté pour ce résumé. |
| C1–C2 · NFR-A-004 NFR-E-005 NFR-E-006 | Attente, double Entrée, refus, panne, succès | Une requête pendant l'attente, projet toujours éditable, alertes textuelles 403/503, brouillon conservé puis vidé au succès, balisage rendu littéral, zéro origine externe. |
| C1–C2 · NFR-A-005 NFR-A-011 | Texte normal ≥ 4,5:1 et aucune nouvelle violation | Dix pièces axe JSON décodées, aucune violation ou règle incomplète. Dialogue vide, attente, refus et succès inclus, contraste contrôlé par axe. Même alerte CSS pour la panne. |
| C2 · NFR-E-001 NFR-E-007 | Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Largeur vérifiée. Échec bloquant UI01 sur les quatre images, 347 pixels chacune. Le résumé apparaît dans les différences. |
| C2 · NFR-S-003 NFR-R-005 | Sessions, clavier et pointeur, stockage réel de test | workflow.test.ts et ui.test.ts passent sur changement de projet, brouillons séparés, conflit et persistance. Ne prouvent pas à eux seuls les autorisations interprojets Java. |

Exploratoire hors blocage selon W4 et W5, zoom 200 %, tactile, autres moteurs, parcours spécifique de dialogue au pointeur sur petit écran et annonces vocales non qualifiés. Aucune certification WCAG.

## Traçabilité, gouvernance et décision

Avis qa_trace en passe locale. Aucune édition précédente à réconcilier. Les résultats du build complet priment sur le succès ciblé. Pas de preuve de livraison Jenkins ni de promotion. Avis qa_governance en passe locale. Registre [missions](../../cycles/001/missions.json) valide par python -B tools/workflow.py --missions docs/stories/034/cycles/001/missions.json, code 0 avant synthèse. Rôles d'auteur et relecture distincts. Git diff --check code 0 et état identique avant rédaction. Mission story_validation sur 7fba426 de 13 h 25 à 13 h 33 environ, plafond 20 minutes, coût non exposé. Seuls rapports, sorties de build et tâches proposées. Aucun changement de code, test, référence visuelle ou historique.

Contexte de validation distinct de la réalisation. Faute de place pour sous-délégation, passes locales selon les TOML qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_navigation, qa_accessibilite, qa_couverture, qa_statique, qa_execution, qa_nonfunctional, qa_trace, qa_governance, qa_synthese et qa_planification. Ces passes ne constituent pas des avis indépendants entre elles. Faire revoir les preuves et les écarts visuels avant décision. Aucune vague corrective.

## Conversion des constats

Créations B01 → 002 (fix_backend, qa_robustesse), UI01 → 003 (fix_interface, qa_navigation). Aucun réemploi ni dépendance technique. Ordre proposé 002 puis 003. Première tâche disponible 002. Pour 003, revue possible immédiatement, remplacement des images interdit sans autorisation explicite. Aucun constat clos. Contrôle strict et vérification de story à conserver avec le bilan. L’avis de conversion concerne uniquement la planification.

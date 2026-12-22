# Story 001 - GO avec réserves

Le 20 décembre 2026, audit UI du [cycle 002](../../cycles/002/suivi.md), master à 494158bbca867727b8e539cac36f518aaf73cdf3. Comparaison de HEAD avec tout le travail local, sans autre base. [Story](../../story.md) · [Édition précédente](../2026-12-20-1316-494158b/index.md).

Les six critères d’acceptation sont vérifiés sur les scénarios obligatoires. Les lectures passent désormais par la passerelle. Les conflits de révision testés préservent les données. Les réserves concernent des combinaisons supplémentaires de commandes, les lectures en erreur et deux cas limites de saisie. Aucune corruption observée. La décision d’intégration revient à l’équipe.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M16](M16.md) | P1 | à confirmer | fix_backend | Aucun | Signaler le conflit entre deux commandes sur le même lien |
| [M17](M17.md) | P2 | à corriger | fix_interface | Aucun | Distinguer une lecture en erreur d’une liste vide |
| [M18](M18.md) | P2 | à confirmer | fix_backend | Aucun | Vérifier les limites des champs de planification |
| [M19](M19.md) | P3 | à corriger | fix_interface | Aucun | Écarter le projet principal des cibles de liaison |

## Périmètre et méthode

git status --short --untracked-files=all donne 284 entrées avant publication. git diff --cached montre 31 ajouts. git diff montre cinq remodifications, cinq suppressions de chemins remplacés par des versions terminées et quatre autres changements. Parmi les 249 fichiers non suivis figurent web, le client généré, les services action et projet, l’idempotence, les migrations V1.2 et V1.3, des tests et documents. L’index Git seul est incomplet. Séparer .idea et l’outillage des agents lors de l’intégration. Aucun changement de code, test, référence visuelle ou index Git pendant l’audit.

Deux contextes sans historique pour qa_perimetre et qa_metier. Réutilisation du premier pour régression, architecture, performance et couverture, du second pour robustesse, sécurité et avis de synthèse. Navigation, accessibilité, exécution, statique et consolidation finales locales. Aucun agent de correction. Le client TypeScript consommé par React appelle les ressources REST. Les services contrôlent droits et transactions avec PostgreSQL. Gradle intègre la SPA à Quarkus.

## Matrice et rapprochement

| Critère et risque | Preuve et résultat |
|---|---|
| 1. Saisie et changement de contexte | workflow.test.ts:3,37,95 et components.test.tsx vérifient renommage, création, modification et isolation des brouillons. M11 résolu par 019, abandon explicite sans écriture. M17 porte sur une lecture dégradée. |
| 2. Identité ou état perdu | ActionStateTest, ProjectStatusTest et testActionWithSchedule valident transitions et planification distincte. UUID et IN_PROGRESS retrouvés après rechargement. M18 concerne seulement les bornes du sous-objet. |
| 3. Duplication d’action | workflow.test.ts:95, testActionLifecycleAndLinks et primaryAndSecondaryProjectsAreMutuallyExclusive vérifient le même UUID une fois par contexte, le retrait et le refus de promotion 409. M14 résolu par 022, y compris les deux ordres liaison/promotion. M19 est ergonomique. |
| 4. Accès et audit | B04 résolu par 017. projectReadsRequirePermissionEvenForOwner et actionReadsRequireEachPermissionEvenForOwner vérifient les refus. GatewayTest, tests de rejeu avec droits révoqués, testAudit et auditOnlyCommittedActionChanges couvrent acteur, objet, horodatage et changements validés. |
| 5. Conflit et rejeu | B05 résolu par 018, la resélection conserve la révision initiale. M12 résolu par 020 sur PATCH simultanés, un succès et un 412. M13 résolu par 021 pour les bornes des clés, noms et titres testés. Les tests de rejeu et de création concurrente contrôlent unicité et divergence. M16 reste hypothétique pour des liens simultanés. |
| 6. Confirmation | action-form.test.tsx, conflict.test.tsx et components.test.tsx vérifient attente, erreur réseau, conservation, réponse tardive et reprise explicite. Deux sessions réelles confirment 412 puis 200. Une nouvelle soumission manuelle à clé neuve après perte de réponse ne bénéficie pas de la garantie de rejeu à clé identique. |
| Documentation et contrat | [Guide](../../../../guides/gestion-projets-actions.md), actionResponseContracts et action-contract.test.ts. Comparaison du client rapportée par 017 et 022. Pas de régénération locale. verify:api utilise git diff qui ignore les fichiers non suivis. |

La [preuve antérieure de redémarrage](../../../../../build/validation/loop008-links-restart.txt) contient cinq réponses comparées égales, 201, 201, 200, 204, 204 avec révisions 0, 0, 1, 3 et 4. Divergence 409, valeur courante préservée, trois CREATE, deux UPDATE, un LINK_ADDED et un LINK_REMOVED. Ce test n’a pas été répété. Aucun accès à la base de développement.

## Commandes depuis la racine

- La revue automatique a refusé la relance de .\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest' puis .\gradlew.bat build en raison du démarrage possible de PostgreSQL Dev Services et de son interprétation du périmètre d’audit. Aucun code de sortie pour cette tentative. Les [commandes de 022](../../cycles/002/task-022.md) avaient retourné 0. [Dix XML](../../../../../build/test-results/test/) du 20 décembre à 13 h 50 relus, 50 réussites dont 23 ActionResourceTest et 15 ProjectResourceTest, zéro échec, erreur ou omission. Aucun fichier src plus récent. La tâche 023 portait sur web et le guide.
- npm.cmd --prefix web test, run check et run lint, code 0 chacun. 16 tests sur cinq fichiers, TypeScript et ESLint verts. M15 résolu par 023. [Rapports npm](../../../../../build/validation/m15-023/) relus, audit complet de 7 à 0, production de 2 à 0, SHA-256 du verrou identique à la copie auditée. Le journal intermédiaire test.log à 15 tests précède l’ajout du test du bundle.
- powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, code 0, une exécution. Compilation Docker Gradle build -x test avec Vite, avertissements de dépréciation Gradle 10. PostgreSQL en mémoire et conteneurs supprimés. 17 réussites en 13,7 secondes, zéro omission, échec ou instabilité.

## Parcours Chromium

[Rapport](../../../../../build/validation/iac-ui-932be8f99353/html/index.html) · [Résultats](../../../../../build/validation/iac-ui-932be8f99353/results.json) · [17 traces](../../../../../build/validation/iac-ui-932be8f99353/artifacts/)

| État et saisie | Attendu vérifié par Playwright |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Quatre comparaisons visuelles conformes. Icônes chargées avant et après actualisation. |
| Liste et fiche, 1280×720 | Tab puis Entrée sélectionnent le projet avec aria-current. Renommage au clavier et relecture. Au pointeur, création de deux projets et deux actions, modification, liaison puis rechargement sur PostgreSQL. Resélection manuelle. |
| Édition, 390×844, clavier et pointeur | Annulation puis abandon explicite au changement de projet sans transfert du brouillon. |
| Deux sessions, 1280×720, pointeur | Resélection après changement distant, ancien If-Match, 412, brouillon intact et enregistrement volontaire avec nouvelle révision. |
| Liaison, 320×800, clavier | Tab, Maj+Tab, flèches et Entrée. Liste filtrée simulée, annulation et retour au déclencheur. Refus 403 simulé avec focus sur alerte, puis 204 réel et focus sur titre de création. |
| Fiche, 320, 390, 768 et 1440×900 | À 100 et 200 % de taille de texte CSS, aucun débordement mesuré, bouton Edit accessible au pointeur. |

Six pièces axe relues (vide deux fois, détail, liaison, refus, succès), aucune violation ni vérification incomplète. Contrôle du focus par assertions, pas de certification WCAG. Restent facultatifs le lecteur d’écran réel et le zoom natif. Aucun parcours par URL de détail prévu. Aucun essai sur le localhost de l’hôte.

La lecture des 17 traces réseau confirme quatre POST 201, un PATCH 200 et un POST 204 dans le parcours persistant. Les deux sessions produisent deux PATCH 200 et un PATCH 412. Les deux parcours de changement de projet comptent chacun quatre créations sans PATCH. La trace au pointeur contient un GET des actions interrompu (net::ERR_ABORTED) dans un scénario avec rechargement. Les assertions finales sur les deux listes réussissent. Aucune erreur 500 dans ces traces.

## Arbitrage et supervision

La synthèse déléguée a confirmé le verdict après relecture de la tâche 003 lignes 41 et 52 et des deux résultats XML. ActionResourceTest.java:141-179 place le POST en position perdante puis gagnante et vérifie 412, ETag, liens et audit dans les deux ordres. Les deux cas passent. Les paires POST/POST et DELETE/DELETE sur le même lien n’ont pas été testées. Cette extension de couverture M16 est prioritaire. Les lectures en erreur de M17 n’annoncent pas de succès d’écriture. La sélection M19 est rejetée par le serveur sans duplication.

Surveiller les 403, 409, 412 et 500, les écritures et audits en double, le volume et la latence des listes non paginées. projectActionReadsStayBounded borne les requêtes de lecture, sans mesurer le rendu ni le coût des contrôles d’écriture. Revoir humainement les fichiers à livrer et les alertes Gradle. Les liens vers build sont temporaires.

## Planification des réserves

qa_planification a réutilisé le contexte du périmètre. Quatre créations, aucun réemploi de tâche et aucun blocage. Les essais de caractérisation précèdent toute correction éventuelle sur 024 et 026. Aucune nouvelle tâche exécutée. Ces compléments restent facultatifs pour la décision de la story.

| Constat | Tâche | Prérequis |
|---|---|---|
| M16 | 024 | Aucun |
| M17 | 025 | Aucun |
| M18 | 026 | Aucun |
| M19 | 027 | Aucun |

Commencer par 024. Deux exemples HTTP accompagnent 024 et 026. Le contrôle strict a retourné 0, ordre 024 à 027 et prochain numéro 028. Git recense 295 entrées après publication, soit les 11 documents ajoutés.

## Reprise ciblée

`$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1405-494158b/M16.md`

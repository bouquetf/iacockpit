# Story 001 - NO GO

Les six critères fonctionnels passent. M27 est résolu. La story demande de mettre à jour le contrat si nécessaire. Cette condition est remplie car le contrat publié annonce une création projet en 200 alors que le serveur répond 201. Le format d’erreur exigé par la tâche 002 ligne 40 manque aussi dans OpenAPI. La spécification ligne 113 impose la publication du contrat dès le lot 1 et la tâche 004 ligne 36 demande des opérations typées. Le défaut préexiste à 036. Il bloque la livraison de la story complète, même si les parcours locaux fonctionnent. Synthèse qa_synthese dans le deuxième contexte, recoupée localement.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B07](B07.md) | P1 | À corriger | fix_contrat | Aucun | Aligner les réponses OpenAPI et le client avec les opérations projet et les erreurs de validation communes |

## Périmètre et méthode

[Story 001](../../story.md), tâches 001 à 036 et [cycle 006](../../cycles/006/suivi.md), 20 décembre 2026 sur master, base HEAD 494158bbca867727b8e539cac36f518aaf73cdf3. Audit sans correction du travail local complet. Au départ, `git status --short --untracked-files=all` compte 358 entrées. `git diff --cached` montre 31 ajouts. `git diff` montre dix modifications et cinq suppressions de documents repris sous les noms -done. Parmi les 323 fichiers non suivis figurent les API, les migrations V1.2 et V1.3, React, le client généré et les références visuelles. L’index seul ne permettrait pas de reproduire le résultat. Réglages IDE et outillage des agents hors produit.

Deux contextes sans historique pour qa_perimetre et qa_metier. Premier contexte repris pour régression, architecture, performance et couverture, deuxième pour robustesse et sécurité. Navigation, accessibilité, exécution et statique locales. Les lectures et commandes React passent par les ressources Quarkus de même origine. Passerelle et propriétaire contrôlent l’accès, les mutations et le journal partagent une transaction. La politique mono-utilisateur autorise l’acteur configuré, sans révocation distincte par projet en exploitation locale. Compose publie sur la boucle locale. Réserver le lancement direct à un environnement isolé car il écoute sur toutes les interfaces. Les guillemets internes de If-Match, hors format émis par le serveur, ne constituent pas une preuve d’écrasement par révision périmée.

## Critères et risques

| Critère | Vérification et résultat |
|---|---|
| 1. Saisir, consulter, modifier | workflow.test.ts:3,37,95 et components.test.tsx:205,267,316. Deux projets avec actions, édition puis relecture après actualisation, changement de projet sans transfert du brouillon. |
| 2. Identité stable et états distincts | ActionStateTest, ProjectStatusTest, ActionResourceTest:783,816. Transitions contrôlées, planification distincte, UUID et IN_PROGRESS retrouvés après rechargement. |
| 3. Lien secondaire | ActionResourceTest:129,250,668 et workflow.test.ts:95. Même action dans deux projets, une occurrence par contexte, rôles exclusifs et retrait contrôlé. |
| 4. Droits, version et journal | GatewayTest, ActionResourceTest:398,509,527,613 et ProjectResourceTest:111,123,282. Contrôle du propriétaire et des droits au rejeu, auteur, date et valeurs audités sur succès. |
| 5. Conflit et rejeu | ActionResourceTest:285,290,319,482 et ProjectResourceTest:46,54,169. Une seule écriture validée, 412 sans écrasement et réponse stable au rejeu. ui.test.ts:58 vérifie la résolution explicite du conflit entre deux sessions. |
| 6. Confirmation | action-form.test.tsx:77,144 et components.test.tsx:316,370,401. Attente, blocage du double envoi, conservation après échec et confirmation seulement après réponse serveur. |

## Rapprochement et contrôles

[M27](../2026-12-20-1636-494158b/M27.md) résolu par 036. `rg -n 'openapi' docs/architecture/architecture-lot-1.md docs/guides/gestion-projets-actions.md web/scripts/generate-api.mjs`, code 0. Lignes 60, 163 et 7 alignées sur /q/openapi?format=json. ActionResourceTest:362 vérifie HTTP 200, JSON et projectId requis. L’ancienne adresse n’a pas été interrogée. Le test vérifie les lectures projet, sans contrôler leur contrat d’écriture.

Depuis la racine, en série avec Corretto 21.

- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0, 37 et 15 tests, puis `.\gradlew.bat build` code 0 en 27 s. Vite exécuté, packaging Quarkus à jour. [Dix XML](../../../../../build/test-results/test/) à 16 h 54, 64 succès sans erreur, échec ni omission. PostgreSQL 18.7 Dev Services distincts, ports 60113 et 49166. Dépréciations Gradle 10 et Hibernate database.generation.
- `npm.cmd --prefix web test` code 0, 36 succès dans cinq fichiers. `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` code 0 chacun, sans diagnostic.
- Contrat en lecture seule, sans régénération ni exécution des exemples HTTP. Le script verify:api ne détecterait pas les fichiers non suivis. Inclure tout web/src/generated dans la revue avant intégration.
- [Audits M15](../../../../../build/validation/m15-023/) relus. audit.json et prod.json à zéro alerte à leur date, SHA-256 du verrou courant et de la copie identiques, 518E355CDD87CFB36B60FD810A59969472234C394D6952F77049FDBA71C660E3.
- [Preuve de reprise antérieure](../../../../../build/validation/loop008-links-restart.txt) relue. Créations 201, PATCH 200, liaison et retrait 204, 409 vérifié, valeur conservée et audits CREATE ×3, UPDATE ×2, LINK_ADDED et LINK_REMOVED ×1. Le fichier ne trace pas la commande de redémarrage. La conservation du volume Compose après redémarrage n’a pas été rejouée pendant cet audit.

## Validation Chromium

`powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, une exécution Compose avec PostgreSQL 17 en mémoire, sans port hôte. [HTML](../../../../../build/validation/iac-ui-b7a6c0016154/html/index.html), [JSON](../../../../../build/validation/iac-ui-b7a6c0016154/results.json), [traces](../../../../../build/validation/iac-ui-b7a6c0016154/artifacts/).

| Écran, état et saisie | Étapes et résultats |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | ui.test.ts:43. Message de liste vide, création désactivée, sans débordement. Comparaison des quatre captures de référence. |
| Liste et fiche, clavier et pointeur, 1280×720 | ui.test.ts:126 et workflow.test.ts:3,95. Tab vers nom et création, Entrée puis sélection active. Renommage, modification, rechargement et resélection. Deux projets, actions et lien persistés. Pas de restauration automatique de la sélection exigée. |
| Brouillons, clavier et pointeur, 390×844 | workflow.test.ts:37. Annulation puis changement accepté, une création dans Beta et aucune fuite vers Alpha. |
| États terminaux, clavier, 1280×720 | ui.test.ts:165. Réouverture de COMPLETED et CANCELLED par accès direct ou Tab depuis le titre de section. Focus dans le champ après frappe, un PATCH de renommage 200. Même UUID, nouveau titre et état verrouillé après rechargement. |
| Liste indisponible, pointeur sur bureau | ui.test.ts:301. Liste simulée, 503 puis refus d’abandon et récupération de Beta. 403 puis abandon accepté et seconde action sans cible. Aucun POST ni PATCH. |
| Erreurs, clavier et pointeur sur bureau | ui.test.ts:217,268,584,622. Reprise des lectures sans écriture implicite. Refus simulé, conservation de la saisie et blocage de la double soumission. Réponse de création perdue après écriture réelle, rejeu sans doublon. |
| Édition et liaison au clavier, bureau et 320×800 | ui.test.ts:351,398,469. Annulation sans sauvegarde, retour du focus au déclencheur. Refus simulé puis confirmation et relecture réelle. |
| Action liée, UUID longs, 320 à 1440 px | ui.test.ts:541. Texte CSS jusqu’à 200 %, sans défilement horizontal ni coupure détectée. |

Relecture visuelle des dernières images des trois traces accessibility.test.ts:18,46,69. Le projet sélectionné au clavier porte un contour de focus visible. À 320×600, le titre long et l’UUID reviennent à la ligne et le bouton Edit reste visible. À 1280×800, le projet actif est marqué dans la liste et son nom figure en tête de fiche.

Les contrôles de focus combinent parcours par Tab et sélection ciblée par rôle. Les annonces vocales, le zoom natif et la manipulation tactile restent à apprécier humainement. Pas de certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches.

Code 0, 28 succès en 20,2 s, aucune omission, erreur ou instabilité. Pile supprimée. Les 28 traces sont lisibles. Les six analyses axe (vide deux fois, détail, liaison, refus et succès) comptent chacune zéro violation et zéro contrôle incomplet.

## Revue et supervision

Empreintes Git et contenu local identiques avant publication. Aucune correction, aucun changement des références visuelles. Surveiller les 403, 409, 412, erreurs serveur, audits en double et temps de chargement des listes. ActionResourceTest:418 borne les lectures SQL du scénario testé. ActionService.java:63-69 vérifie chaque projet lié lors des écritures, sans mesure de charge. Les artefacts de build sont temporaires. Décision d’intégration réservée à l’équipe.

Reprise ciblée sur demande via `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1657-494158b/B07.md`.

## Planification

qa_planification a repris le premier contexte. B07 → 037, tâche créée avec son exemple HTTP, sans réemploi, dépendance ni blocage de planification. La tâche est disponible et n’a pas été exécutée. Le contrôle initial proposait 037. Le contrôle strict a renvoyé 0, ordre 037, prochain numéro 038. Liens vérifiés. Les 362 entrées Git incluent les quatre nouveaux documents. Les empreintes des fichiers préexistants et de leur état Git restent identiques.

# Story 001 - GO avec réserves

Les six critères obligatoires sont vérifiés. Le blocage B06 et les trois écarts M24 à M26 du cycle 005 sont résolus. Seule réserve, le chemin du contrat diverge dans le document d'architecture. Synthèse qa_synthese dans le deuxième contexte, recoupée localement.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M27](M27.md) | P3 | à corriger | fix_contrat | Aucun | Aligner le chemin OpenAPI dans le document d'architecture |

## Périmètre et méthode

[Story 001](../../story.md), tâches 001 à 035 et [cycle 005](../../cycles/005/suivi.md), comparés au [dernier audit](../2026-12-20-1605-494158b/index.md). Le 20 décembre 2026 sur master, base HEAD 494158bbca867727b8e539cac36f518aaf73cdf3. Audit de tout le travail local sans correction. Avant publication, `git status --short --untracked-files=all` compte 347 entrées. `git diff --cached` montre 31 ajouts, `git diff` 9 modifications et cinq suppressions de documents repris sous les noms -done. Parmi les 312 fichiers non suivis figurent React, le client généré, les ressources et services métier et les migrations V1.2 et V1.3. L'index seul ne permettrait pas de reproduire le résultat. Écarter les réglages .idea et l'outillage des agents du périmètre produit.

Deux contextes sans historique pour qa_perimetre et qa_metier. Réutilisation du premier pour régression, architecture, performance et couverture, du second pour robustesse et sécurité. Navigation, accessibilité, exécution et statique locales. Le client React appelle les ressources Quarkus sur la même origine. Passerelle et vérifications du propriétaire précèdent les changements persistés avec audit transactionnel. Compose publie sur la boucle locale uniquement. Le lancement direct écoute sur toutes les interfaces avec acteur fixe, à réserver à un environnement isolé. Les formes non contractuelles de If-Match, notamment les guillemets internes retirés par les parseurs, ne font pas partie des révisions émises et reçues dans le parcours couvert.

## Critères obligatoires

| Critère et risque | Preuves et résultats |
|---|---|
| 1. Saisie et consultation | workflow.test.ts:3,37,95 et components.test.tsx:205,267,316. Deux projets avec actions, modification et relecture après actualisation, changement de projet sans transfert du brouillon. |
| 2. Identité et états | ActionStateTest, ProjectStatusTest, ActionResourceTest:783,816. Transitions contrôlées, planification distincte, UUID et IN_PROGRESS stables après rechargement. |
| 3. Lien secondaire | ActionResourceTest:129,250,668 et workflow.test.ts:95. Même action dans deux projets, une occurrence par contexte, rôles exclusifs et retrait contrôlé. |
| 4. Droits, version et journal | GatewayTest, ActionResourceTest:398,509,527,613 et ProjectResourceTest:111,123,282. Contrôle du propriétaire et des droits au rejeu, auteur, date et valeurs audités sur succès. |
| 5. Conflit et rejeu | ActionResourceTest:285,290,319,482 et ProjectResourceTest:46,54,169. Une seule écriture validée, 412 sans écrasement et réponse stable au rejeu. ui.test.ts:58 vérifie la résolution explicite du conflit entre deux sessions. |
| 6. Confirmation | action-form.test.tsx:77,144 et components.test.tsx:316,370,401. Attente, blocage du double envoi, conservation après échec et confirmation seulement après réponse du serveur. |

## Rapprochement du cycle 005

- B06, tâche 032. ProjectDetail.tsx:58–66,120 synchronise le focus sur le titre de section. components.test.tsx:101 contrôle la saisie immédiate et la resélection. Voir les quatre variantes Chromium ci-dessous.
- M24, tâche 033, résolu. ActionResourceTest:231,362. Champ absent ou nul refusé en 400 sans lien, audit supplémentaire ni changement de révision. Même clé réutilisable en 204. projectId requis dans build/openapi/openapi.yaml:71–77 et web/src/generated/models/ActionProjectLinkRequest.ts:25.
- M25, tâche 034, résolu. ActionService.java:174–176 vérifie la version avant insertion. ActionResourceTest:290 et ConcurrentPatchAssertions.race synchronisent les deux transactions avant écriture. 200 et 412, une révision, un audit UPDATE, un fuseau gagnant et rejeu stable.
- M26, tâche 035. ActionForm.tsx:64–72 conserve le choix pendant la panne et revalide la cible. components.test.tsx:119 couvre aussi son retrait. Voir le scénario Chromium ci-dessous.

## Exécution et preuves

Depuis la racine, en série avec Corretto 21.

- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0 en 36 s, 37 et 15 tests, puis `.\gradlew.bat build` code 0 en 55 s avec compilation Vite et packaging. [Dix XML](../../../../../build/test-results/test/) à 16 h 33, 64 succès sans erreur, échec ni omission. PostgreSQL 18.7 Dev Services distincts e8e0a82150a3 et 0e4a4ac6f3a6. Dépréciations Gradle 10 et Hibernate database.generation.
- `npm.cmd --prefix web test` code 0, 36 succès dans cinq fichiers. `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` code 0 chacun, sans diagnostic.
- Contrat en lecture seule, sans régénération ni exécution des exemples HTTP. Le script verify:api ne détecterait pas les fichiers non suivis. Inclure tout web/src/generated dans la revue avant intégration.
- [Audits M15](../../../../../build/validation/m15-023/) relus. audit.json et prod.json à zéro alerte, SHA-256 du verrou courant et de la copie identiques, 518E355CDD87CFB36B60FD810A59969472234C394D6952F77049FDBA71C660E3.
- [Preuve de reprise antérieure](../../../../../build/validation/loop008-links-restart.txt) relue. Créations 201, PATCH 200, liaison et retrait 204, 409 vérifié, valeur conservée et audits CREATE ×3, UPDATE ×2, LINK_ADDED et LINK_REMOVED ×1. Le fichier ne trace pas la commande de redémarrage. La conservation du volume Compose après redémarrage n'a pas été rejouée pendant cet audit.

## Validation Chromium

`powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, une exécution Compose avec PostgreSQL 17 en mémoire, sans port hôte. [HTML](../../../../../build/validation/iac-ui-a611e95e6d4c/html/index.html), [JSON](../../../../../build/validation/iac-ui-a611e95e6d4c/results.json), [traces](../../../../../build/validation/iac-ui-a611e95e6d4c/artifacts/).

| Écran, état et saisie | Étapes et résultats |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | ui.test.ts:43. Message de liste vide, création désactivée, sans débordement. Comparaison des quatre captures de référence. |
| Liste et fiche, clavier et pointeur, 1280×720 | ui.test.ts:126 et workflow.test.ts:3,95. Tab vers nom et création, Entrée puis sélection active. Renommage, modification, rechargement et resélection. Deux projets, actions et lien persistés. Pas de restauration automatique de la sélection exigée. |
| Brouillons, clavier et pointeur, 390×844 | workflow.test.ts:37. Annulation puis changement accepté, une création dans Beta et aucune fuite vers Alpha. |
| B06, clavier, 1280×720 | ui.test.ts:165. Réouverture de COMPLETED et CANCELLED par accès direct ou Tab depuis le titre de section. Focus dans le champ après frappe, un PATCH de renommage 200. Même UUID, nouveau titre et état verrouillé après rechargement. |
| M26, pointeur sur bureau | ui.test.ts:301. Liste simulée, 503 puis refus d'abandon et récupération de Beta. 403 puis abandon accepté et seconde action sans cible. Aucun POST ni PATCH. |
| Erreurs, clavier et pointeur sur bureau | ui.test.ts:217,268,584,622. Reprise des lectures sans écriture implicite. Refus simulé, conservation de la saisie et blocage de la double soumission. Réponse de création perdue après écriture réelle, rejeu sans doublon. |
| Édition et liaison au clavier, bureau et 320×800 | ui.test.ts:351,398,469. Annulation sans sauvegarde, retour du focus au déclencheur. Refus simulé puis confirmation et relecture réelle. |
| Action liée, UUID longs, 320 à 1440 px | ui.test.ts:541. Texte CSS jusqu'à 200 %, sans défilement horizontal ni coupure détectée. |

Les contrôles de focus combinent parcours par Tab et sélection ciblée par rôle. Les annonces vocales, le zoom natif et la manipulation tactile restent à apprécier humainement. Pas de certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches.

Code 0, 28 succès en 20,4 s, aucune omission, erreur ou relance. Pile supprimée. Les 28 traces sont lisibles. Les six analyses axe (vide deux fois, détail, liaison, refus et succès) comptent chacune zéro violation et zéro contrôle incomplet.

## Revue et supervision

Empreintes Git et produit identiques avant publication. Aucune correction, aucun changement des références visuelles. Surveiller les 403, 409, 412, erreurs serveur, audits en double et temps de chargement des listes. ActionResourceTest:418 borne les lectures SQL du scénario testé. ActionService.java:63–69 contrôle chaque projet lié lors des écritures, sans mesure de charge. Les artefacts de build sont temporaires. Décision d'intégration réservée à l'équipe.

Reprise ciblée sur demande via `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1636-494158b/M27.md`.

## Planification

qa_planification a repris le premier contexte. M27 → 036, tâche documentaire créée et disponible sans dépendance, réemploi ni blocage. Aucune exécution. Aucun exemple HTTP nécessaire, car le contrat reste inchangé. Contrôle strict réussi, code 0, ordre 036, prochain numéro 037. Git recense 350 entrées, soit trois documents supplémentaires.

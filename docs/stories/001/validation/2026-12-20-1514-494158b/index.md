# Story 001 - GO avec réserves

Le 20 décembre 2026, audit UI du [cycle 003](../../cycles/003/suivi.md), master 494158bbca867727b8e539cac36f518aaf73cdf3. [Story](../../story.md) et tâches 001 à 027, HEAD comparé à tout le travail local. [Édition précédente](../2026-12-20-1405-494158b/index.md).

Les six critères passent sur les scénarios obligatoires. Les quatre réserves portent sur des cas secondaires de saisie, de reprise et de choix proposés. La première concerne une nouvelle soumission depuis le navigateur après perte de réponse. Le rejeu obligatoire à clé identique est vérifié côté serveur. Aucune perte de données persistées observée. La décision d’intégration revient à l’équipe.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M20](M20.md) | P1 | à confirmer | fix_interface | Aucun | Reprendre une création après perte de réponse |
| [M21](M21.md) | P2 | à corriger | fix_interface | Aucun | Protéger le nom saisi pendant la création du projet |
| [M22](M22.md) | P2 | à corriger | fix_interface | Aucun | Signaler une erreur de lecture des projets et permettre la reprise |
| [M23](M23.md) | P3 | à corriger | fix_interface | Aucun | Écarter les transitions impossibles pour une action terminée ou annulée |

## Périmètre et méthode

git status --short --untracked-files=all donne 306 entrées. git diff --cached montre 31 ajouts. git diff montre 9 modifications et 5 suppressions de chemins de tâches renommées localement. 271 fichiers non suivis, dont web, 31 fichiers générés, services et tests, migrations Flyway et preuves. L’index Git seul est incomplet. Séparer .idea et outils des agents du produit à la revue. Empreinte de la liste Git inchangée avant publication. Aucune modification du produit, des tests, des références visuelles ou de l’index Git pendant la validation.

Deux contextes sans historique pour qa_perimetre et qa_metier. Premier réutilisé pour régression, architecture, performance et couverture. Second pour robustesse et sécurité. Navigation, accessibilité, exécution et statique locales. React appelle les ressources via le client TypeScript, puis les services passent par la passerelle et les transactions PostgreSQL. Gradle intègre la SPA dans Quarkus. Pas de consommateur antérieur de ces sources dans HEAD.

## Matrice et rapprochement

| Critère et risque | Preuve et résultat |
|---|---|
| 1. Saisie et changements de contexte | workflow.test.ts:3,37,95 et components.test.tsx vérifient renommage, création, modification et isolation des brouillons. M17 résolu par 025, distinction entre refus et liste d’actions vide, relance sans écriture. M21 et M22 concernent le formulaire de création et les lectures des projets. |
| 2. Identité ou état perdu | ActionStateTest, ProjectStatusTest et ActionResourceTest:765 vérifient transitions et planification distincte. UUID et IN_PROGRESS retrouvés après rechargement. M18 résolu par 026, scheduleLimits:56 couvre 50 admis et 51 refusés en POST et PATCH pour trois champs. M23 porte sur les options UI. |
| 3. Duplication d’action | workflow.test.ts:95, ActionResourceTest:230,271,617 valident UUID partagé, exclusion du double rôle et retrait. M19 résolu par 027, action-form.test.tsx:79 et ui.test.ts:314 vérifient les cibles de liaison. |
| 4. Accès et audit | GatewayTest et tests REST des lectures, droits révoqués au rejeu et auditOnlyCommittedActionChanges:562 confirment les refus, l’acteur, la date et les valeurs des écritures validées. Portée locale mono-utilisateur. |
| 5. Concurrence et rejeu | ActionResourceTest:129,265,431, ProjectResourceTest et ui.test.ts:58. Rejeu sans doublon et 412 sans écrasement. M16 résolu par 024, les courses sur le même lien ne laissent qu’une écriture. M20 concerne des clés différentes. |
| 6. Faux succès | action-form.test.tsx:35,102, components.test.tsx et UI en conflit vérifient attente, refus et conservation du brouillon avant confirmation. |

## Contrôles depuis la racine

- Java 21, PostgreSQL Dev Services isolé. `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0, 34 + 15 tests, puis `.\gradlew.bat build` code 0, Vite inclus. [Dix XML](../../../../../build/test-results/test/) frais, 61 succès sans omission, erreur ni échec. Avertissements de dépréciation Gradle 10 et propriété Hibernate database.generation.
- Node 24, `npm.cmd --prefix web test`, `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` code 0 chacun, 18 tests sur cinq fichiers, TypeScript et ESLint sans diagnostic. M15, les deux [rapports npm](../../../../../build/validation/m15-023/) indiquent zéro vulnérabilité et le SHA-256 du verrou est identique à la copie auditée. npm ci dans Docker indique également zéro.
- Guide docs/guides/gestion-projets-actions.md, OpenAPI produit et client relus sur les opérations concernées. Trois maxLength de 50, deux routes project-links, tests actionResponseContracts. Pas de régénération ni de comparaison exhaustive. git diff du script verify:api ignorerait les fichiers non suivis. Vérifier leur inclusion avant intégration.
- [Preuve antérieure de redémarrage](../../../../../build/validation/loop008-links-restart.txt) relue. Deux 201, PATCH 200, liaison et retrait 204 concordants, 409 vérifié, valeur conservée et audits CREATE 3, UPDATE 2, LINK_ADDED et LINK_REMOVED 1 chacun. Le fichier ne contient pas les commandes de redémarrage. Pas de redémarrage persistant rejoué dans cette passe.

## UI vérifiée sous Chromium

`powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` code 0, une exécution Compose isolée avec PostgreSQL en mémoire, pile supprimée. 19 succès en 15,2 s sans omission ni instabilité. [Rapport](../../../../../build/validation/iac-ui-334c16e950b0/html/index.html), [JSON](../../../../../build/validation/iac-ui-334c16e950b0/results.json) et [19 traces](../../../../../build/validation/iac-ui-334c16e950b0/artifacts/).

| Écran, état, saisie | Attendu et observé sans écart sur ces assertions |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | ui.test.ts:44, message vide, bouton inactif, captures conformes sans débordement. |
| Liste et fiche, clavier et pointeur, Desktop Chrome 1280×720 | ui.test.ts:126 et workflow.test.ts:3,95. Tab vers nom puis création, Entrée, sélection active, modification, rechargement et resélection. Deux projets, actions et lien réellement persistés. Pas de restauration automatique de la sélection exigée. |
| Changement de contexte, 390×844, clavier et pointeur | workflow.test.ts:37, annuler puis accepter le changement, un POST pour Beta et aucune fuite vers Alpha. Conflit de deux sessions et reprise explicite sur bureau, ui.test.ts:58. |
| Fiche, clavier, bureau et 320×800 | ui.test.ts:163,196,243,314. Lecture 503 simulée puis reprise sans perte, abandon sans sauvegarde. Liste de projets simulée pour les liaisons, focus sur titre, annulation et retour au déclencheur, refus 403 simulé puis confirmation réelle et relecture. |
| Action liée, UUID longs, 320 à 1440 px | ui.test.ts:386, texte CSS jusqu’à 200 %, pas de défilement horizontal ni coupure détectée. |

Six analyses axe (vide deux fois, détail, liaison, refus et succès), zéro violation et zéro contrôle incomplet. Vérifications par Playwright, aucune exploration de l’hôte. Vérifier humainement les annonces vocales, le contraste des états non analysés et les cibles tactiles physiques. Aucune certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches.

## Revue et supervision

Surveiller les 403, 409, 412, 500, créations ou audits en double, latence et volume des listes non paginées. projectActionReadsStayBounded borne les lectures testées, sans mesure de charge sur les écritures multiliens. Ne pas exposer ce cockpit mono-utilisateur hors du contexte local. Les pièces sous build sont temporaires. Les exemples HTTP historiques n’ont pas été exécutés, vérifier les guillemets de l’ETag dans task-002-examples-done.http:13,27 avant usage. Aucun agent de correction.

Avis qa_synthese dans le second contexte, consolidé localement. Les réserves M20 à M23 sont facultatives pour l’acceptation de la story.

Reprise ciblée sur demande uniquement via `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1514-494158b/M20.md`.

## Planification

qa_planification a réutilisé le premier contexte. Quatre créations UI indépendantes sans réemploi, blocage ou changement d’API. Aucune exécution de ces tâches. Commencer par 028 avec un test de caractérisation.

| Constat | Tâche | Prérequis |
|---|---|---|
| M20 | 028 | Aucun |
| M21 | 029 | Aucun |
| M22 | 030 | Aucun |
| M23 | 031 | Aucun |

Contrôle strict réussi, code 0, ordre 028 à 031 et prochain numéro 032. Git recense 315 entrées après publication, soit les neuf documents ajoutés. La liste initiale est inchangée hors livrables.

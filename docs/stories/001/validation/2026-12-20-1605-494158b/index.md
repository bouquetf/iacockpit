# Story 001 - NO GO

Le 20 décembre 2026 à 16 h 05, le contrôle obligatoire Chromium échoue au renommage d’une action annulée. La saisie au clavier n’atteint pas le formulaire. Le serveur n’a reçu aucune demande de renommage. Ce résultat prime sur les deux passages antérieurs de la tâche 031. B06 bloque la validation. M24 à M26 sont secondaires.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B06](B06.md) | P0 | à corriger | fix_interface | Aucun | Fiabiliser le focus à la réouverture d’une action |
| [M24](M24.md) | P2 | à corriger | fix_backend | Aucun | Refuser une liaison sans projet cible |
| [M25](M25.md) | P2 | à confirmer | fix_backend | Aucun | Départager deux premières planifications concurrentes |
| [M26](M26.md) | P3 | à corriger | fix_interface | Aucun | Protéger la cible de liaison pendant une panne de liste |

## Périmètre et méthode

[Story 001](../../story.md), tâches 001 à 031 et [cycle 004](../../cycles/004/suivi.md). [Audit précédent](../2026-12-20-1514-494158b/index.md). Branche master, HEAD 494158bbca867727b8e539cac36f518aaf73cdf3 comparé à l’ensemble du travail local. git status --short --untracked-files=all donne 326 entrées avant audit, git diff --cached montre 31 ajouts et git diff 9 modifications et 5 suppressions de chemins de tâches et exemples repris en -done. 291 fichiers non suivis, dont 65 sous web et les services, migrations et tests. L’index Git seul est incomplet. Séparer .idea et outils .agents et .codex du produit. Aucun commit ni modification des sources, tests ou références visuelles.

Deux contextes sans historique pour qa_perimetre et qa_metier. Le premier a repris régression, architecture, performance et couverture. Le second a repris robustesse et sécurité. Navigation, accessibilité, exécution et statique locales. Le client React et les ressources Quarkus sont nouveaux par rapport à HEAD. Le client généré appelle les ressources via la même origine. Les services passent par la passerelle, les transactions et Flyway. Le profil de droits fixe de l’acteur local exclut un scénario réel de révocation dynamique en cours d’édition. Compose publie seulement sur la boucle locale. En démarrage direct, vérifier l’écoute toutes interfaces avant usage hors environnement isolé.

## Matrice des critères obligatoires

| Critère, risque | Parcours et résultat vérifié |
|---|---|
| 1. Saisie et consultation | workflow.test.ts:3,37,95 et components.test.tsx:133,194,243. Créer deux projets et leurs actions, renommer, modifier et changer de contexte sans transférer les brouillons. |
| 2. Identité, état et planification | ActionStateTest, ProjectStatusTest et ActionResourceTest:765. Transitions contrôlées et planification distincte. UUID et IN_PROGRESS retrouvés après rechargement. |
| 3. Action référencée | ActionResourceTest:129,230,617 et workflow.test.ts:95. Même UUID dans deux projets, une occurrence, retrait et exclusion du cumul des rôles. M24 et M26 concernent des chemins secondaires. |
| 4. Droits, révision et journal | GatewayTest et tests REST de propriété, refus et rejeu. ActionResourceTest:347,476,562 et ProjectResourceTest.testAudit vérifient les opérations permises, l’acteur, la date et les valeurs pertinentes, sans audit de succès après refus. |
| 5. Concurrence et rejeu | ActionResourceTest:129,265,431, ProjectResourceTest et ui.test.ts:58. Rejeu sans doublon et 412 sans écrasement. Le risque M25 porte sur une course spécifique à une création simultanée d’échéance, sans conflit mal traité observé dans les parcours requis. |
| 6. Confirmation | action-form.test.tsx:77,144 et components.test.tsx:243,297. Attente, conservation sur refus et confirmation seulement après réponse de l’API. Aucun 202 renvoyé par les routes actuelles. |

## Rapprochement du cycle 004

- M20 résolu par 028. ui.test.ts:549 laisse le serveur créer puis coupe la réponse. Deux tentatives identiques, même clé et même UUID, un seul objet après rechargement pour chaque type. La clé reste limitée au formulaire actif.
- M21 résolu par 029. components.test.tsx:297 et ui.test.ts:511 vérifient le verrou, un seul POST, le nom réutilisable après 403 simulé et l’effacement après confirmation.
- M22 résolu par 030. components.test.tsx:41,99 et ui.test.ts:194 distinguent refus, absence et panne. Reprise sans écriture avec UUID et deux brouillons conservés. Le choix seul pendant une panne suivie d’une navigation est distinct.
- M23, verrou validé mais parcours 031 partiellement bloqué par B06. action-form.test.tsx, conflict.test.tsx et ui.test.ts:164. Les deux états terminaux restent verrouillés. Renommage conservé après rechargement pour COMPLETED uniquement. Le 412 terminal simulé exige une nouvelle sauvegarde explicite.

## Commandes et preuves

Depuis la racine, Corretto 21 et Node 24.22.1, en série.

- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0, 34 et 15 tests, puis `.\gradlew.bat build` code 0 avec Vite. [Dix XML](../../../../../build/test-results/test/) à 16 h 01, 61 succès sans échec, erreur ni omission, deux démarrages PostgreSQL 18.7 Dev Services distincts. Avertissements de dépréciation Gradle 10 et Hibernate database.generation.
- `npm.cmd --prefix web test`, `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint` code 0 chacun, 33 succès Vitest dans cinq fichiers, TypeScript et ESLint sans diagnostic.
- Contrat en lecture seule. build/openapi/openapi.yaml:64-75,260,300 confirme les trois limites de 50, les routes de liaison et le champ facultatif M24, concordant avec web/src/generated/models/ActionProjectLinkRequest.ts:25. Pas de régénération. verify:api ignorerait les fichiers non suivis. Inclure les 31 fichiers générés à la revue. Les exemples HTTP historiques n’ont pas été exécutés.
- [Audits npm M15](../../../../../build/validation/m15-023/) relus, audit.json et prod.json à zéro alerte. SHA-256 du verrou identique à la copie auditée, 518E355CDD87CFB36B60FD810A59969472234C394D6952F77049FDBA71C660E3. Aucun nouvel audit du registre.
- [Preuve antérieure de redémarrage](../../../../../build/validation/loop008-links-restart.txt) relue. Deux 201, PATCH 200, liaison et retrait 204, 409 vérifié, valeur conservée et audits CREATE 3, UPDATE 2, LINK_ADDED et LINK_REMOVED 1 chacun. Le fichier ne trace pas la commande de redémarrage, persistance après redémarrage non rejouée ici.

## Parcours Chromium

`powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, une exécution Compose avec PostgreSQL 17 en mémoire et port interne uniquement. [Rapport](../../../../../build/validation/iac-ui-0661a6dc0b70/html/index.html), [JSON](../../../../../build/validation/iac-ui-0661a6dc0b70/results.json), [traces](../../../../../build/validation/iac-ui-0661a6dc0b70/artifacts/).

| Écran, état, saisie | Attendu et résultat observé |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | ui.test.ts:43. Message vide et création désactivée, captures conformes sans débordement. |
| Liste et fiche, clavier et pointeur, 1280×720 | ui.test.ts:126 et workflow.test.ts:3,95. Tab vers nom et création, Entrée puis sélection active. Renommage, modification, rechargement et resélection. Deux projets, actions et lien persistés. Pas de restauration automatique de la sélection exigée. |
| Brouillons, clavier et pointeur, 390×844 | workflow.test.ts:37. Annulation puis changement accepté, une création dans Beta et aucune fuite vers Alpha. Conflit de deux sessions sur bureau et reprise explicite, ui.test.ts:58. |
| Erreurs, clavier et pointeur sur bureau | ui.test.ts:194,245,511,549. Résultats M20 à M22 ci-dessus. Liste simulée pour la reprise des lectures, focus initial positionné avant Tab sur la fiche. |
| Édition et liaison au clavier, bureau et 320×800 | ui.test.ts:278,325,396. Abandon sans sauvegarde, focus au titre puis retour au déclencheur après annulation. Refus simulé puis confirmation et relecture réelle. M26 non exercé. |
| Action liée, UUID longs, 320 à 1440 px | ui.test.ts:468. Texte CSS jusqu’à 200 %, sans défilement horizontal ni coupure détectée. |
| Renommage au clavier, 1280×720 | ui.test.ts:164-192. COMPLETED vérifié. Échec bloquant CANCELLED, voir B06. Titre Initial intact, focus sur le titre de section après frappe et aucun second PATCH. |

Code 1, 24 succès et un échec en 23,4 s, aucune omission. Pile supprimée. Les 25 archives de trace sont lisibles. Les six analyses axe (vide deux fois, détail, liaison, refus et succès) comptent chacune zéro violation et zéro contrôle incomplet. Vérifications par Playwright, sans exploration de l’hôte. Vérifier humainement les annonces vocales, le zoom natif et les cibles tactiles. Pas de certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches.

## Revue et supervision

Synthèse qa_synthese dans le second contexte consolidée localement. Empreintes du statut et des fichiers produit identiques avant publication. Aucune correction. Surveiller les 403, 409, 412, erreurs serveur, audits en double et temps de chargement des listes non paginées. projectActionReadsStayBounded borne les lectures SQL du scénario testé, sans mesure de charge. Les artefacts de build sont temporaires. Décision d’intégration réservée à l’équipe.

Reprise ciblée sur demande via `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1605-494158b/B06.md`.

## Planification

qa_planification a réutilisé le premier contexte. Quatre créations indépendantes, sans réemploi ni blocage de planification. Aucune exécution. Commencer par 032 pour rétablir la validation obligatoire.

| Constat | Tâche | Prérequis |
|---|---|---|
| B06 | 032 | Aucun |
| M24 | 033 | Aucun |
| M25 | 034 | Aucun |
| M26 | 035 | Aucun |

Contrôle strict réussi, code 0, ordre 032 à 035, prochain numéro 036. Les deux exemples HTTP de 033 et 034 sont destinés à une pile de test isolée. Git recense 337 entrées, soit onze documents supplémentaires. Empreinte produit inchangée.

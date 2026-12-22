# Story 001 — Audit UI du cycle 010 — NO GO

La suite Chromium échoue avant le rejeu de la création d’action. L’inspection IntelliJ reste incomplète et signale des erreurs SQL et des avertissements dans les exemples HTTP. M34 est traitable indépendamment de l’export IDE.

- Cause stable : ide.profile.coverage
- Cause stable : tests.replay.shared-project-name
- Cause stable : workflow.python.inspections
- Cause stable : ide.persistence.resolution
- Cause stable : ide.http.environment
- Cause stable : ide.http.response-header-access

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester la couverture du profil IntelliJ |
| [M34](M34.md) | P1 | à corriger | fix_interface | Aucune | Isoler les projets des scénarios de rejeu |
| [B09](B09.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Confirmer la résolution Python |
| [B13](B13.md) | P1 | à corriger | fix_outillage | [B18](B18.md) | Résoudre la colonne et la fonction PostgreSQL |
| [B19](B19.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier les variables dans le client HTTP |
| [B20](B20.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier la lecture des ETag des exemples HTTP |

## Portée et preuves

21 décembre 2026, 15 h 58, branche story/001-projets-actions, base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec travail local. [Story entière](../../story.md), [seuils du cycle](../../cycles/010/qualite.md). Le plan conserve le périmètre initial. Aucun changement de code pendant cet audit.

Git a relevé 557 fichiers suivis en écart avec la base, dont 131 ajouts sous src et web. Par rapport à HEAD, 49 modifications hors index dont 10 sous src et web. Inclure aussi IfMatch.java, ActionServiceTest.java et generation.test.mjs hors suivi. Le périmètre recouvre Java, migrations, passerelle, client généré, React, tests et outillage. Exclure les documents locaux de cadrage, ADR, guide workflow et autres stories. Préserver .idea/db-forest-config.xml seul indexé. Profil Project_Default.xml local déjà différent de HEAD, sans customHeadersEnabled et avec JvmTaintAnalysis au niveau WARNING. Ne pas présumer du profil chargé.

### Matrice fonctionnelle et non fonctionnelle

| Critère et risque | Cas, seuil et résultat sur la cible | Preuve |
|---|---|---|
| C1 perte après saisie | Deux projets et actions, édition puis relecture conformes | workflow.test.ts:3,95 et ProjectResourceTest |
| C2 état confondu avec la planification | UUID stables, IN_PROGRESS et OPEN visibles après recharge et resélection. Planification indépendante vérifiée côté service | workflow.test.ts:95, ActionServiceTest, ActionStateTest |
| C3 doublon | Un UUID dans les deux contextes. Projet principal refusé comme secondaire | ActionResourceTest.primaryAndSecondaryProjectsAreMutuallyExclusive, ui.test.ts:469 |
| C4 autorisation et audit | SecurityGateway.enforce avant rejeu. Refus et séparation propriétaire, audit des seuls changements validés, 400 sans mutation sur quatre révisions mal formées | ActionResourceTest:369,483,618,679 et ReplayAssertions:66 |
| C5 perte ou concurrence | Une seule écriture concurrente de lien ou de planification, 412 sans écrasement. Rejeu du projet et de la liaison vérifiés, création d’action bloquée avant émission | concurrentCommandsOnSameLinkCommitOnce, concurrentFirstSchedulesCommitOnlyOneUpdate, ui.test.ts:58,469,795 |
| C6 succès prématuré | Refus 403 et 204 perdu sans succès, brouillon conservé puis confirmation explicite sur 204 reçu. Parcours POST action incomplet | action-form.test.tsx, ui.test.ts:469,781 |
| Performance C3 | Statistiques Hibernate, 1, 10, 100 liens, deux requêtes préparées avec ou sans liens, une si accès au projet refusé. Coût mémoire estimé linéaire en résultats | ActionRepository.findForProject, ActionResourceTest:483-541. Un passage, aucun objectif de latence fixé |
| Stockage et reprise | Migration et conflits vérifiés sur tests, rejeu sérialisé par transaction dans IdempotencyService:45. Pas de restauration réelle exigée par ce cycle | FlywayMigrationTest, ActionResourceTest. Surveiller délais de verrou, 409, 412 et reprises sans journaliser les charges utiles |
| Confidentialité et exploitation | Identité locale, droits et cloisonnement testés. Restreindre l’accès au journal qui contient des valeurs métier. Pas de sondage externe, de mesure sous charge ni de nouveau bilan des dépendances | SecurityGateway.enforce, ActionService et tests de refus. Risques exploratoires hors seuils du cycle |

### Contrôles sur la révision locale

Les preuves locales ci-dessous se trouvent dans build/validation sauf mention contraire. Les commandes ont été mutualisées avec le coordinateur du cycle. Les valeurs sont données en erreurs puis avertissements.

| Outil et portée | Méthode et sortie | Diagnostics et preuve |
|---|---|---|
| Gradle 9.9.4 et Corretto 21.0.8 | `.\gradlew.bat build --warning-mode all` à la racine, 0 en 68 s, compileJava et compileTestJava à jour, packaging réussi | 0 / 0 projet, build010b.log. 79 tests dans build/test-results/test, 0 omis, dont 42 action REST, 22 projet REST et 3 unitaires ActionService. Pas de sources integrationTest séparées |
| Checkstyle du build | checkstyleMain et checkstyleTest exécutés, 0 | 0 / 0, build/reports/checkstyle/main.xml et test.xml |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd dans web, run check et run lint avec --max-warnings 0, chacun 0 | 0 / 0, web010b-check.log et web010b-lint.log |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd dans web, test et run build, chacun 0 | 0 / 0, 45 tests sur 7 fichiers, web010b-test.log et web010b-build.log |
| Python | python -B -m unittest discover -s DOSSIER, quatre codes 0 hors restriction temporaire | 23 tests, 0 échec, avertissements inconnus, [détail](../../cycles/010/suivi.md) |
| OpenAPI Generator 7.28.0 | npm.cmd --prefix web run generate:api sur deux copies sans sources de test, puis check, lint, test et build, 0 | 0 / 0 du projet, 34 fichiers identiques, api010/schema2.log et trois diff vides, dérive détectée dans proof-drift.diff |
| IntelliJ Project Default | get_file_problems errorsOnly=false sur 157 chemins, delta final contrôlé, code sans objet | 2 erreurs, 264 avertissements et 3 faibles, ide010/scope.json. Inspect Code complet indisponible, compteurs complets inconnus |
| Playwright 1.66.1 | `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` à la racine, une fois, sortie 1 | 1 échec, 29 succès, aucun ignoré ni instable, avertissements inconnus. iac-ui-282ca518eee5/results.json, html/index.html, 30 traces sous artifacts |

Notifications externes distinctes du code contrôlé. La JVM signale le partage de classes limité après extension du chemin bootstrap et les tests ciblés une instrumentation dynamique Mockito. Le générateur prévient du support bêta OpenAPI 3.1. Les comparaisons de sortie compensent partiellement ce risque. Notifications Git de normalisation LF/CRLF. Relecture ciblée des ajouts de code, tests et commentaires en anglais, sans écart repéré dans le delta du cycle.

### Conception

Les ressources partagent IfMatch.parseRevision, qui accepte les entiers nus ou cités et distingue absence, syntaxe et conflit. La règle de transition reste côté serveur, les filtres de ProjectEditor et ActionForm en reproduisent le sous-ensemble utile. Vérifier leur parité à chaque extension. Les composants utilisent des propriétés ciblées et le client via api.ts. Aucun sous-type divergent repéré. Les services coordonnent validation, passerelle, dépôts et audit. Les tests de service substituent les collaborateurs et les tests REST reprennent les effets persistants. Garder la mémorisation de commande simple et commune si elle évolue. Aucun besoin d’abstraction supplémentaire établi.

Hors critères figés, à examiner en amélioration. Après perte d’une réponse PATCH, ActionForm.tsx:98,118 renouvelle la clé et peut afficher un 412 attribué à un autre utilisateur. Aucun écrasement démontré. Tester la même intention avant d’étendre le mécanisme de reprise des liaisons. ProjectList.tsx:39 suggère également de vérifier l’unicité du nom sans contrainte correspondante. Ces observations ne changent pas le contrat C5 à clé identique.

### UI et accessibilité

Chromium dans Docker sur réseau isolé, un worker, pile fermée après exécution. Les preuves viennent de la suite commune et de ses traces, sans second lancement.

| Écran, état, saisie | Étapes et attendu | Observation |
|---|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Ouvrir la liste, consulter le message et le bouton désactivé sans débordement | Vérifié, quatre comparaisons visuelles, ui.test.ts:40 |
| Projets et actions réels, bureau et 390×844 | Créer, éditer, changer de projet au pointeur ou clavier, refuser puis accepter l’abandon et recharger | Vérifié, brouillon isolé et valeurs conservées après resélection, workflow.test.ts. La sélection automatique n’est pas exigée |
| Liaison 320×800 | Tab, Entrée, annulation, retour au déclencheur, Maj+Tab et flèche. Attendre le focus sur le refus 403 simulé puis le titre après 204 | Vérifié, ui.test.ts:401–463. Perte de réponse ligne 469, liste filtrée simulée, écriture réelle, deux 204 identiques et une révision, confirmation seulement au retour |
| Reprise POST action au pointeur sur bureau | Sélectionner la source, perdre le 201 puis réessayer pour retrouver un seul UUID | Échec P1 avant soumission, deux boutons homonymes, ui.test.ts:795, results.json:1219 et trace 6068f. La preuve du POST projet reste verte |

Six rapports axe joints au JSON, deux listes vides, détail, liaison, refus et liaison réussie. Zéro violation, zéro contrôle incomplet. Redistribution et texte CSS à 200 % contrôlés. Contrastes CSS calculés par la revue à 4,55 pour les erreurs et 5 pour les boutons. Zoom natif, tactile, masquage du focus, dialogues et annonces au lecteur d’écran à vérifier humainement. Certains tests ciblent directement des boutons. Aucune certification WCAG. Pas d’autre URL isolée disponible pour une exploration après fermeture. Vérifier également l’identification des projets homonymes dans ProjectList:62 et l’abandon d’une cible de liaison lors de Save Action dans ActionForm:201, à titre exploratoire.

### Rapprochement

[Audit complet précédent](../20261220-214216-0aba098/index.md) et [reprise ciblée](../20261220-215732-0aba098/index.md). M29 vérifié par les quatre contre-exemples de m29-010 puis les 64 tests REST. M30 vérifié par les deux générations et la dérive volontaire sur copie. M31 vérifié par la suite standard et la [sonde distincte](../../cycles/010/task-053.md) rapportant une seule liaison et un audit SQL, sortie console non archivée séparément. M32 vérifié par workflow.test.ts:95 et ident010/after.txt qui rejette un UUID masqué et un état altéré. M33 vérifié par les trois tests unitaires. Les résultats techniques de 051 à 055 n’autorisent aucune clôture dans cet audit. Les anciennes vérifications IDE 041, 043 à 045, 047, 048 et 050 restent suspendues à 040, sans preuve complète de résolution ni régression établie.

### Reçus et indépendance

[Registre](missions.json), [missions du cycle](../../cycles/010/missions.json). Chaque lancement a été précédé du contrôle des mandats. Contextes neufs, sans historique, lecture seule. Modèles et coûts non exposés. Heures locales approximatives, enveloppe par mission déclarée trois minutes, temps individuels non instrumentés.

- 15 h 59 à 16 h 00, v1 critères et tests. v0 périmètre repris localement après refus de place.
- 16 h 00 à 16 h 02, v3 conception. v2, v4 à v8 en passes locales de régression, robustesse, sécurité, performance et préparation des scénarios faute de places disponibles au début de la vague.
- 16 h 02 à 16 h 03, v9 couverture, v10 et v11 revue locale des contrôles statiques et non fonctionnels. Exécution par le coordinateur du cycle et qa_execution. v12 et v13 navigation et accessibilité sur les observations Chromium, jusqu’à 16 h 05. Vague de correction non applicable.
- Dès 16 h 05, v14 traçabilité et v15 gouvernance. Depuis 008 et 009, passage de 29/29 à 29/30, nouvelle collision de données. Le contrôle IDE reste incomplet comme en 009. Le fichier scope.json de 15 h 55 précède les quatre fichiers UI à 15 h 57. Le parent signale un nouveau contrôle sans diagnostic sur ces quatre fichiers, sans export complet. Conserver le relevé uniquement comme preuve partielle.
- Gouvernance défavorable à la clôture. Les registres passent tools/workflow.py. Auteurs et relecteurs déclarés distincts, reprise consommée pour 052 et 053. Les passes locales ne valent pas revue indépendante. Profil IDE modifié hors mandat avant cet audit, auteur inconnu, à préserver et comparer sur copie. Trois anciens sujets Git français (0b1756e, 7a24c1b, 3ed8395), aucune réécriture. Aucun accès de production identifié.
- 16 h 06 à 16 h 07, v16 synthèse indépendante, NO GO confirmé pour M34 et le contrôle IDE. Avant intégration, faire revoir humainement les passes substituées, le profil et les durées non attestées. Les contrôles Git intermédiaires retrouvent le même HEAD et le même diff produit. Écritures du coordinateur limitées au présent dossier.

## Planification

Le contrôle initial de validation-tasks-fr a retrouvé B18 → 040, B09 → 042 et B13 → 046. Conserver les liens historiques des prompts. Pour 046, utiliser le périmètre actuel de B13, y compris hashtextextended. La migration de test V9.9.9__fix_h2.sql est désormais suivie par Git. La laisser en place.

La première tâche du [plan](../../story/) est 040, P0. Elle requiert un poste ou runner capable d’exporter Inspect Code. Seule la fidélité de la couverture est exigée pour cette étape. Les diagnostics sont ensuite traités séparément. La reprise de [M34](M34.md) est indépendante de cet accès.

De 16 h 07 à 16 h 09, v17 qa_planification a créé uniquement les prompts 056, 057 et 058. M34 → 056 sans prérequis, fix_interface et qa_navigation. B19 → 057 et B20 → 058 après 040, fix_outillage et qa_statique comme pour 040, 042 et 046. Aucun nouveau contrat API ni exemple HTTP requis. Aucune exécution ou clôture. Les mandats, dépendances, signatures, commandes et références ont été rapprochés des fiches.

- `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/2026-12-21-155854-a9341fc/index.md --strict` a rendu 0. Ordre pour ces fiches après prise en compte des prérequis — 040, 042, 046, 056, 057, 058. Numéro suivant 059.
- `python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` a rendu 0. Le plan global conserve les priorités antérieures et propose immédiatement 040, 051, 052, 056, 053, 054, 055. Les tâches 051 à 055 attendent la décision du coordinateur sur les preuves. Ne pas les dupliquer.
- Contrôle Git final, HEAD et diff suivi inchangés. Huit fichiers du dossier et trois prompts neufs hors suivi. Aucun commit ni publication.

# Story 001 — Audit UI du cycle 011 — NO GO

Les 30 parcours Chromium réussissent, y compris les deux reprises de création et la liaison. L’intégration reste bloquée par la politique de droits, l’écoute réseau à qualifier hors conteneur et le contrôle IntelliJ incomplet.

- Cause stable : ide.profile.coverage
- Cause stable : gateway.authorization.implicit-allow
- Cause stable : quarkus.host.nonlocal-binding
- Cause stable : workflow.python.inspections
- Cause stable : ide.persistence.resolution
- Cause stable : ide.http.environment
- Cause stable : ide.http.response-header-access

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester la couverture du profil IntelliJ |
| [M35](M35.md) | P1 | à corriger | fix_droits | Aucune | Refuser les opérations sans autorisation explicite |
| [M36](M36.md) | P1 | à confirmer | fix_backend | Aucune | Vérifier l’écoute locale hors conteneur |
| [B09](B09.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Confirmer la résolution Python |
| [B13](B13.md) | P1 | à corriger | fix_outillage | [B18](B18.md) | Résoudre la colonne et la fonction PostgreSQL |
| [B19](B19.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier les variables dans le client HTTP |
| [B20](B20.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier la lecture des ETag des exemples HTTP |

## Périmètre et état du dépôt

Le 21 décembre 2026 à 16 h 18, branche story/001-projets-actions, base commune master 494158bbca867727b8e539cac36f518aaf73cdf3 et HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec travail local. [Story entière](../../story.md), [seuils 011](../../cycles/011/qualite.md) et [010](../../cycles/010/qualite.md), [édition précédente](../2026-12-21-155854-a9341fc/index.md).

Git montre 507 ajouts et 21 modifications de la base à HEAD, sans suppression ni renommage. Le diff suivi base vers travail porte sur 557 chemins. Le socle Java, les migrations, le client généré, React, les tests et l’outillage sont concernés. Hors périmètre, documents locaux de cadrage, autres stories, ADR et guide workflow. À l’ouverture, 49 modifications hors index dont 10 sous src et web. Ajouter au périmètre les trois fichiers non suivis IfMatch.java, ActionServiceTest.java et generation.test.mjs. Le premier est indispensable à la compilation des deux ressources. Seul .idea/db-forest-config.xml est indexé. Le profil .idea/inspectionProfiles/Project_Default.xml a perdu l’option customHeadersEnabled avant audit. Ces deux changements externes sont préservés.

Seul web/tests/e2e/ui.test.ts a changé depuis les contrôles du cycle 010 dans le périmètre exécutable. Empreinte SHA-256 vérifiée sur disque, 6C105BB4916FADB491C69CA550AF330CAB89F8F6CD465C178256B657DB90EFDC. Aucun changement de code durant l’audit. Les résultats Java, Python et génération sont repris de 010, les contrôles web et Chromium de 011.

## Matrice des critères et risques non fonctionnels

| Critère, risque | Attendu et résultat | Preuve |
|---|---|---|
| C1 perte de saisie | Deux projets et leurs actions créés et modifiés, données conservées après rechargement et resélection | workflow.test.ts:3–34,95–172, ProjectResourceTest |
| C2 état et planning confondus | UUID visibles et stables, IN_PROGRESS et OPEN distincts. Planification indépendante vérifiée au niveau service | workflow.test.ts:95, ActionServiceTest:42–86, ActionStateTest |
| C3 duplication | Même UUID dans deux contextes. Projet principal refusé comme secondaire | workflow.test.ts:174–191, ActionResourceTest.primaryAndSecondaryProjectsAreMutuallyExclusive |
| C4 autorisation et audit | Refus testés sur acteur étranger et politique simulée. Audit de l’acteur, date, objet et changements validés. Échec de la règle de refus implicite M35, écoute hors Compose à confirmer M36 | DefaultGatewayTest:15, GatewayTest:22, ActionResourceTest:483,618,679 et AuditService:18–22 |
| C5 concurrence et perte de réponse | Rejeu à clé identique sans doublon et 412 sans écrasement. Une seule écriture concurrente de lien ou planification | ActionResourceTest concurrentCommandsOnSameLinkCommitOnce, concurrentFirstSchedulesCommitOnlyOneUpdate, ui.test.ts:58,469,781 |
| C6 succès anticipé | Brouillon conservé lors du 403 ou de la perte de réponse. Confirmation du lien uniquement après réception du 204 | action-form.test.tsx:222–259, ui.test.ts:469–524,743–819 |
| Volume C3 | Statistiques Hibernate sur 1, 10 et 100 liens, deux requêtes préparées avec ou sans liens, une pour un projet refusé. Mémoire estimée linéaire en résultats | ActionRepository.findForProject et ActionResourceTest:483–541. Une série, pas de seuil de latence |
| Reprise et stockage | Migrations et concurrence testées. Verrou PostgreSQL par clé transactionnelle. Une liaison et une entrée LINK_ADDED | FlywayMigrationTest, IdempotencyService:45, sql011.txt:2. Restauration réelle hors seuils |
| Confidentialité et exploitation | Réserver les journaux contenant des titres à l’acteur habilité. Surveiller délais de verrou, 409, 412 et reprises sans recopier les corps | AuditLog et services. Aucune charge externe ni nouvelle analyse des dépendances. Les tests de politique simulée ne qualifient pas M35 |
| Maintenabilité et portabilité | Build et contrôles web validés, inspection bloquée | Voir diagnostics et revue de conception. Pas de preuve sur clone vierge |

## Contrôles et preuves sur a9341fc avec travail local

Dossiers sous build/validation sauf mention contraire. Commandes à la racine mutualisées avec le coordinateur. Compteurs en erreurs puis avertissements.

| Outil, version et portée | Méthode et sortie | Diagnostics, preuve et statut |
|---|---|---|
| Gradle 9.9.4, Corretto 21.0.8, Java et paquet | `.\gradlew.bat build --warning-mode all`, 0 en 68 s, compileJava et compileTestJava à jour | 0 / 0 projet, build010b.log. 79 tests dans build/test-results/test, 0 omis, 42 ActionResourceTest, 22 ProjectResourceTest et 3 ActionServiceTest. Pas de suite integrationTest supplémentaire |
| Checkstyle du build | checkstyleMain et checkstyleTest, 0 | 0 / 0 dans build/reports/checkstyle/main.xml et test.xml |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd --prefix web run check puis run lint, seuil 0, chacun 0 | 0 / 0, web011-check.log et web011-lint.log |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd --prefix web test puis run build, chacun 0 | 0 / 0, 45 tests sur 7 fichiers, web011-test.log et web011-build.log |
| Python, version non relevée | python -B -m unittest discover -s DOSSIER, quatre codes 0 après levée de la restriction temporaire | 23 tests, 0 échec, avertissements inconnus, [détail](../../cycles/010/suivi.md) |
| OpenAPI Generator 7.28.0 | npm.cmd --prefix web run generate:api sur deux copies sans sources de test puis check, lint, test et build, 0 | 0 / 0 projet. 34 fichiers identiques, api010/schema2.log et trois diff vides. Variation volontaire détectée dans proof-drift.diff |
| IntelliJ Project Default | get_file_problems errorsOnly=false sur 157 chemins, delta ui.test.ts sans diagnostic selon [056](../../cycles/011/task-056.md), sortie sans objet | 2 erreurs, 264 avertissements et 3 faibles, ide010/scope.json. Profil complet non attesté, totaux réels inconnus. Bloqué |
| Playwright 1.66.1 | `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, une exécution par ui11, 0 | 30 succès, aucun ignoré, instable ou échoué en 23,07 s, avertissements inconnus. ui011.log, iac-ui-83d80c640a39/results.json, html/index.html et 30 traces sous artifacts |

Le build de l’image exclut les tests Java. La preuve Java vient de Gradle. Notifications externes distinctes du projet, partage de classes limité après extension du chemin bootstrap JVM, support bêta OpenAPI 3.1 dans le générateur et normalisation LF/CRLF par Git. Changements de code, tests et commentaires relus en anglais dans le delta du cycle. Trois sujets de commits historiques français (3ed8395, 7a24c1b, 0b1756e), sans réécriture.

## Conception et relecture de régression

Les ressources délèguent l’analyse de révision à IfMatch.parseRevision, qui distingue absence (428), syntaxe (400) et conflit traité par les services (412). Les contrôles d’état de l’interface facilitent la saisie, ActionState reste la règle serveur. Les services coordonnent validation, dépôts et audit transactionnel. AuthorizationService et ActorProvider ont chacun une méthode substituable. Les doubles couvrent les appels mais masquent le défaut de la politique réelle. Cette dernière ignore deux paramètres de son contrat. Ajouter une opération ne demande aujourd’hui aucune décision explicite. M35 découle de la règle de refus existante, indépendamment du contrôle de propriétaire.

Le couplage ProjectResource vers ActionService puis ProjectService compliquera une extraction des modules. Aucun découpage supplémentaire requis pour le lot. Garder la mémorisation des intentions simple et vérifier la parité des règles de transition à chaque extension. Aucun consommateur livré dans la base 494158b. Le durcissement des révisions laisse les formats valides intacts.

Améliorations hors seuils figés, sans transfert en corrections obligatoires. Après perte d’une réponse PATCH d’action, ActionForm.tsx:116–120 renouvelle la clé et peut afficher un faux conflit 412. Aucun doublon ni écrasement établi. Le guide décrit le rejeu HTTP avec la clé initiale, le critère C5 porte sur une clé identique. Vérifier également une migration V1.2 peuplée, une panne avant sauvegarde de la clé et une réponse 202 hors contrat. Ces hypothèses ne changent pas le résultat des commandes conformes.

## Rapprochement des éditions

M34 vérifié sur les deux scénarios de création, noms distincts, sélection exacte et comptage avant clic. L’édition précédente signalait 29/30 contre 30/30 pour 011. La tâche 056 était déjà terminée avant cet audit. M29 passe de quatre échecs à zéro dans m29-010 et 64 tests REST passent. M30 confirmé par les deux générations et la dérive volontaire. M31 confirmé par Chromium et sql011.txt. M32 confirmé par workflow.test.ts et les deux contre-exemples de ident010/after.txt. M33 confirmé par les trois tests unitaires. Les tâches 051 à 055 restent ouvertes faute de profil complet, sans nouvelle correction demandée ici. Les vérifications IDE 041, 043 à 045, 047, 048 et 050 restent suspendues à 040 et non revérifiées. Aucun ancien prompt réécrit.

B18, B09, B13, B19 et B20 reprennent les observations de 010 sur fichiers inchangés. Le relevé à la volée ne certifie ni la couverture réelle, ni les plugins, ni l’indexation. Vérifier le profil versionné sur une instance isolée et obtenir l’export XML. Ne pas fermer l’instance de l’utilisateur. Le connecteur ne propose pas cette inspection complète.

## UI et accessibilité

Chromium dans Docker sur réseau isolé, un worker, pile fermée après exécution. Pas de nouvelle URL isolée disponible pour une exploration supplémentaire. Résultats issus du passage unique du cycle.

| Écran, état, saisie | Étapes et attendu | Observation et preuve |
|---|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Ouvrir la liste, consulter le message et le bouton désactivé sans débordement | Vérifié, quatre comparaisons visuelles, ui.test.ts:40 |
| Projets et actions réels, 1280×720 et 390×844 | Créer, éditer, changer de projet au pointeur ou clavier, refuser puis accepter l’abandon et recharger | Vérifié, brouillon isolé et valeurs conservées après resélection, workflow.test.ts, traces 13975, e6af5 et 3b864. La sélection automatique n’est pas exigée |
| Liaison 320×800 | Tab, Entrée, annulation, retour au déclencheur, Maj+Tab et flèche. Attendre le focus sur le refus 403 simulé puis le titre après 204 | Vérifié, ui.test.ts:398–465. Perte de réponse ligne 469, liste filtrée simulée, écriture réelle, deux 204 identiques et une révision, confirmation seulement au retour |
| Reprises POST au pointeur sur bureau | Perdre le premier 201, vérifier le brouillon puis réessayer et recharger | Vérifié, ui.test.ts:781–819. Une clé et un UUID identiques sur les deux tentatives pour chaque création. Un seul résultat visible |

À 320×600, création réelle sans débordement horizontal (trace 9f2ca). Redistribution des identifiants longs à quatre largeurs et texte CSS à 100 et 200 %. Six rapports axe joints au JSON. Zéro violation, zéro contrôle incomplet. Vérifications manuelles restantes sur zoom natif, tactile, masquage du focus et annonces au lecteur d’écran. Certaines étapes ciblent directement des boutons. Aucune certification WCAG. Le focus du refus 403 est piloté par le composant. Le texte à 200 % est attesté par ui.test.ts:721–724 et les résultats Chromium, sans mesure indépendante du contraste dans cette édition. sql011.txt et ui011.log se trouvent directement sous build/validation, vérifiés par le coordinateur.

## Reçus et indépendance

[Registre](missions.json) et [cycle 011](../../cycles/011/missions.json). Chaque délégation précédée du contrôle des mandats. Contextes neufs sans historique, hormis les reprises des deux profils UI. Aucun fichier produit confié en écriture. Lectures par Git, PowerShell, Python, journaux et traces. Modèles et coûts non exposés. Horaires locaux approximatifs, durée individuelle non instrumentée, plafonds de trois minutes par mission.

- 16 h 18–20, v1 périmètre et v2 critères. 16 h 20–24, v3 conception, v4 régression, v5 robustesse, v6 sécurité, v8 navigation et v9 accessibilité. Faute de place, v7 performance traitée localement par contrôle des assertions Hibernate. Cette passe ne vaut pas revue indépendante.
- 16 h 24–26, v10 couverture. 16 h 26–27, v11 statique et v12 non fonctionnel sur les preuves mutualisées avec ui11 et le coordinateur. 16 h 27–29, v13 navigation et v14 accessibilité sur le passage réel. La reprise de v8 a d’abord été signalée expirée. Un second lecteur v13 a donc examiné les mêmes traces. Aucun second lancement de suite. Vague 5 sans objet.
- Vers 16 h 29, v16 gouvernance défavorable à la clôture. Les deux registres sont valides et les auteurs et relecteurs distincts. Aucune sortie de mandat établie, durées et appels externes non vérifiables à partir des registres seuls. Le budget des deux cycles est consommé. La réserve sur la passe locale de performance a déclenché une contre-revue indépendante v19. v19 confirme les bornes SQL, avec une réserve exploratoire sur la croissance du stockage et l’attente par clé. Aucun objectif chiffré de latence imposé.
- v15 traçabilité défavorable à la clôture. C1–3 et C5–6 étayés, C4 bloqué. La comparaison des correctifs 010 et 011 confirme le seul changement de ui.test.ts. Progression Chromium de 29/29 en 009 à 29/30 en 010 puis 30/30 en 011. L’IDE reste incomplet depuis 009. Les résultats Python sont déclarés dans le reçu 010, sans contrôle indépendant du journal brut.
- 16 h 30, v17 synthèse indépendante NO GO, inspection partielle et arbitrage demandé sur C4. Le coordinateur retient M35 au vu de l’exigence explicite de refus par défaut et des opérations déjà branchées par 002 et 003. M36 est à confirmer sur le lancement hôte documenté, sans inférer une exposition effective.

## Planification

Le contrôle initial de validation-tasks-fr a retrouvé cinq tâches ouvertes. La première du plan est [040](../../story/task-040.md) pour B18, P0. Elle exige un export Inspect Code sur un poste ou runner isolé. Après 040, réutiliser 042 pour B09, 046 pour B13, 057 pour B19 et 058 pour B20. Ces cinq tâches relèvent de fix_outillage et de la relecture qa_statique. Les liens historiques restent intacts. Pour 046 inclure hashtextextended et garder en place la migration de test V9.9.9__fix_h2.sql désormais suivie.

Les deux causes nouvelles sont indépendantes de 040. M35 correspond à 059, fix_droits. M36 correspond à 060, fix_backend. Relecture qa_securite pour les deux. Aucun changement de contrat API ni exemple HTTP supplémentaire. Les tâches 051 à 055 restent en attente de décision sur la preuve IDE malgré leur disponibilité mécanique dans le plan. Aucun correctif, aucune clôture ni relance de cycle dans cette passe.

De 16 h 30 à 16 h 32, v18 qa_planification a créé uniquement les deux prompts [059](../../story/task-059.md) et [060](../../story/task-060.md). Profils, dépendances, commandes et signatures rapprochés des fiches. Le contrôle `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-161835-a9341fc/index.md --strict` rend 0. Ordre pour ces fiches après prise en compte des prérequis, 040, 042, 046, 057, 058, 059, 060. Numéro suivant 061.

La commande complète `python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` rend 0 et propose immédiatement 040, 051, 052, 059, 060, 053, 054 et 055. Une première lecture tronquée du JSON par le pipeline PowerShell avait interrompu le producteur. Git retrouve le même HEAD, le même diff produit et le même fichier déjà indexé. Neuf pièces dans cette édition et deux prompts hors suivi. Aucun commit ni publication.

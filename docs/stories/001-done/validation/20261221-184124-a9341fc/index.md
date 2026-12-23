# Story 001 — Audit UI du cycle 013 — NO GO

21 décembre 2026, F:/work/Current/dev/iacockpit, story/001-projets-actions, base commune master 494158bbca867727b8e539cac36f518aaf73cdf3 et HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec travail local. [Story](../../story.md), [seuils](../../cycles/013/qualite.md), [suivi](../../cycles/013/suivi.md), [édition précédente](../20261221-181129-a9341fc/index.md).

L’avis de gouvernance est défavorable pour la répétition de deux contrôles sans écriture. L’inspection complète manque pour l’état final et les diagnostics antérieurs restent à qualifier. Les contrôles d’exécution confirment les corrections du type de clé du journal et du contraste au survol. Seule leur validation IDE demeure bloquée dans les tâches 061 et 062. Le seuil qualité de zéro erreur et zéro avertissement, faibles inclus, n’est pas établi.

- Cause stable : governance.audit.repeated-checks
- Cause stable : ide.profile.coverage
- Cause stable : api.generated.inspections
- Cause stable : web.typescript.inspections
- Cause stable : gradle.tasks.description
- Cause stable : ide.persistence.resolution
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : ide.http.environment
- Cause stable : ide.http.response-header-access

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B10](B10.md) | P1 | à confirmer | fix_contrat | Aucune | Qualifier les symboles publics générés |
| [B11](B11.md) | P1 | contrôle bloqué | fix_interface | Aucune | Confirmer les signatures Vitest modifiées |
| [B12](B12.md) | P1 | contrôle bloqué | fix_outillage | Aucune | Vérifier le témoin négatif Gradle |
| [B13](B13.md) | P1 | à corriger | fix_outillage | Aucune | Résoudre les références JPA et PostgreSQL |
| [B14](B14.md) | P1 | à confirmer | fix_backend | Aucune | Vérifier les points d’entrée de tests Java |
| [B15](B15.md) | P1 | à confirmer | fix_backend | Aucune | Qualifier les usages indirects Java |
| [B19](B19.md) | P1 | à confirmer | fix_outillage | Aucune | Résoudre les variables des exemples |
| [B20](B20.md) | P1 | à confirmer | fix_outillage | Aucune | Vérifier la lecture des ETag dans le client HTTP |
| [M37](M37.md) | P1 | contrôle bloqué | fix_backend | Aucune | Confirmer l’inspection du mapping et de son test |
| [M38](M38.md) | P2 | contrôle bloqué | fix_accessibilite | Aucune | Confirmer l’inspection du survol et de son test |

## Périmètre et conception

Git, racine du dépôt. Branche et HEAD, merge-base master HEAD, status --short --untracked-files=all, diff --cached, diff local et diff 494158b. Entre base et HEAD, 507 ajouts et 21 modifications. Comparaison brute au travail local, 551 fichiers suivis. Seul .idea/db-forest-config.xml est indexé. Profil .idea/inspectionProfiles/Project_Default.xml modifié extérieurement, laissé intact. Exclusion des changements documentaires locaux du plan, des autres stories, des spécifications, ADR et guide workflow. Les six retraits de 040, 041, 042, 050 avec exemple et 054 correspondent à des renommages en -done à contenu identique.

Du formulaire aux ressources REST, aux services et à la persistance, le périmètre couvre les six critères, le client et le packaging. Sur 71 fichiers web ajoutés dans les commits, 34 générés et quatre références visuelles. Delta applicatif local de 22 fichiers, dont cinq non suivis indispensables à la reproduction, IfMatch.java, LocalBindingTest.java, ActionServiceTest.java, AuditLogTest.java et generation.test.mjs. Un diff suivi seul omettrait notamment la classe IfMatch nécessaire aux ressources. Sous build/validation, correctifs001-013.patch SHA-256 0674660dca91e203a7a1ab082993d845f80054819be751954a9e14a060c6c298, contrôle inverse à blanc réussi. Ajouts applicatifs examinés en anglais, contrôle linguistique non exhaustif. Docstring française héritée de cycle.py:1 et sujets 3ed8395, 7a24c1b et 0b1756e à signaler sans réécriture.

- Responsabilités et dépendances (SRP, DIP). ProjectResource.java:34,128 appelle ActionService, qui dépend de ProjectService aux lignes 35,69. Le cycle de packages compliquera une extraction, hors périmètre du lot actuel. App.tsx:6–11 gère la sélection, ProjectDetail.tsx:67–78 coordonne les brouillons.
- OCP et DRY. ActionState.java:8–15 reste l’autorité, ActionForm.tsx:40–43 filtre les choix à l’écran. Vérifier les deux côtés si les transitions changent. La comparaison de révision nullable est répétée dans ActionService.java:117,212,238 et ProjectService.java:89. Les points d’entrée actuels imposent IfMatch.java:8–23. Pour un futur appel Java direct, préférer une révision obligatoire après le contrôle du rejeu.
- LSP et ISP. Le contrat AuthorizationService.java:6 expose une décision unique. SecurityGateway.java:23 consomme les deux résultats testés par GatewayTest.java:22,34.
- KISS et YAGNI. ActionForm.tsx:82–175 concentre conflit, enregistrement et lien, avec deux clés indépendantes. Les scénarios diffèrent suffisamment pour ne pas imposer une abstraction commune.
- Régression. Aucun DTO ou client généré changé localement depuis HEAD. Les guillemets internes et +1 sont refusés (ActionResourceTest.java:400–415). Une clé historique sans acteur reste réservée avec 404 (ProjectResourceTest.java:95), sans essai de montée de version sur une base 1.2 peuplée en 013.

## Matrice métier et risques non fonctionnels

| Critère et scénario | Oracle et observation | Preuves |
| --- | --- | --- |
| C1 projets et actions, édition puis recharge | Deux projets distincts, saisies conservées après resélection. Vérifié | ProjectDetail.tsx:85–125, workflow.test.ts:3,95–173 |
| C2 identité et échéances | Les UUID et états restent visibles, le serveur distingue état et planification. Vérifié | workflow.test.ts:114–173, ActionResourceTest:882 et ActionServiceTest:43–71 |
| C3 A lié à B | Une seule occurrence du même UUID, projet principal conservé. Vérifié | workflow.test.ts:174–191, ActionResourceTest:526–535 |
| C4 autorisation avant rejeu | Huit couples permis, six commandes rejouées par un acteur étranger refusées avec 403 sans données, ETag, Location ni mutation, rejeu local préservé | DefaultGatewayTest:46–132, DenyAllAuthorizationService:15–23 |
| C4 journal | Acteur, date, objet et changements dans la transaction. SERIAL et Integer concordent. Les deux audits et les quatre migrations conservent leurs empreintes, réinsertion après annulation. Plafond de séquence 2 147 483 647 à surveiller | AuditService:17–22, ActionResourceTest:483,618,679 et AuditLogTest:25–58, key013/history-{before,after}.txt |
| C5 perte 204, concurrence et révision | Même clé et révision, un seul incrément. 409 si contenu divergent, 428 sans révision, 412 périmé sans écrasement. Vérifié | ui.test.ts:535–591, ProjectResourceTest:110–122,328 et ActionResourceTest:287–321,575–593. sql011.txt:2 prouve historiquement un lien et un audit, sans recomptage SQL en 013 |
| C6 attente, refus et confirmation | Brouillon conservé, pas de succès après perte, confirmation et focus après rejeu. Vérifié | action-form.test.tsx:72,175,206 et ui.test.ts:535,809 |
| Performance locale | Deux requêtes préparées pour 1, 10 et 100 liens avec et sans inclusion, une pour 404. Assertions satisfaites. Aucun seuil p95 | ActionResourceTest:504–543, statistiques Hibernate |
| Reprise et stockage | Flyway, rollback et rejeu testés. Pas de nouvelle restauration de volume ni de redémarrage persistant, hors seuils 010 à 013 | FlywayMigrationTest, key013 et [audit historique au redémarrage partiel](../20261220-214216-0aba098/index.md) |
| Confidentialité | Confiance dans le poste et acteur local fixe. Restreindre l’accès aux noms et titres du journal. Pas de nouvelle analyse réseau des dépendances | LocalActorProvider:11–19, ActionService:97 et ProjectService:73 |
| Portabilité et UI | Compilation et paquet local réussis. Inspection incomplète. Chromium isolé seul | key013/build.log, ide012 et ui013.log |

### Supervision et pistes hors critères figés

Les mesures de lecture ne couvrent pas les mutations. ActionService.java:62–69 peut charger les projets un par un selon les liens. Les listes intégrales consomment une mémoire proportionnelle aux projets et actions, et ActionForm.tsx:59–68 filtre les projets à chaque frappe. Mesurer avant optimisation les mutations sur 10, 100 puis 1 000 liens, p95, mémoire et saturation du pool. Suivre attentes de verrou (IdempotencyService.java:45–47), rejeux, 409, 412 et 5xx sans contenu ni clé. Un fournisseur renvoyant null exposerait SecurityGateway.java:24 à une erreur, hors contrat local observé.

La revue statique propose quatre extensions de tests. Elles n’établissent ni écrasement, ni doublon à clé identique, ni succès prématuré, et ne modifient pas les seuils du cycle.

- Choisir une cible de lien puis Save Action. Le PATCH réussi ferme l’éditeur sans enregistrer le lien (ActionForm.tsx:70,115–120,204 et ProjectDetail.tsx:153–156). Discuter la conservation de la cible ou un abandon explicite. Le cas réciproque est protégé ligne 294. Le changement d’action en panne de liste prévu en 035 est distinct.
- Couper la réponse d’un PATCH après validation et soumettre à nouveau. Une nouvelle clé (ActionForm.tsx:119) expose à un 412 sur sa propre révision. Mesurer clé, audit et révision, sans confondre ce cas avec le rejeu de lien de 053.
- Après POST 201, couper le GET de liste puis réessayer la lecture. La saisie et la clé sont effacées après succès (ProjectList.tsx:32–36, ActionForm.tsx:132–139). Étudier une confirmation indépendante de la liste pour éviter la ressaisie volontaire avec une nouvelle clé.
- Au clavier, 412 vide puis GET 503. Contrôler le focus et la reprise sans PATCH automatique. Le focus d’erreur est explicitement géré pour le lien (ActionForm.tsx:170–172). Éviter les suites concurrentes sur une même base à cause des suppressions globales dans ProjectResourceTest:159–164 et ActionResourceTest:723.

## Contrôles sur la révision locale

Commandes à la racine, journaux sous build/validation. Codes des reçus du cycle recoupés avec les rapports. Seules les preuves d’origine sont retenues, les deux répétitions de statique sont écartées. Le build hôte précède la modification du survol, le build Docker suivant l’intègre (index-D1rFHJcj.css dans ui013.log).

| Outil, version et portée | Méthode et sortie | Erreurs / avertissements, résultat et preuve |
| --- | --- | --- |
| Java 21, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all` 0 | 0 / 0 projet. key013/build.log, 84 s, 10 tâches exécutées sur 18. compileJava et compileTestJava à jour, test et quarkusBuild exécutés. 13 XML sous build/test-results/test, 98 succès sans échec, erreur ni omission, dont 42 ActionResourceTest. integrationTest et nativeTest sans sources |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | 0 / 0, build/reports/checkstyle/{main,test}.xml, 39 fichiers principaux et 18 de test |
| Quarkus 3.40.2, PostgreSQL 17.12 | `.\gradlew.bat quarkusDev -Ddebug=false`, code 0 avant et après selon reçu, `.\gradlew.bat test --tests '*AuditLogTest'` 1 puis 0 | Deux erreurs asynchrones de schéma avant, aucune après. key013/fresh-before.log, migrated-before.log, pristine-after.log, migrated-after.log et tests sur deux bases. Dépréciation externe ci-dessous |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd --prefix web run check puis run lint, 0 chacun | 0 / 0, seuil ESLint zéro. color013/check.log et lint.log. Client généré hors ESLint, vérifié séparément |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd --prefix web test, 1 EPERM puis 0. run build via Gradle et Docker, 0 | 0 / 0 projet. 47 succès sur sept fichiers color013/test-retry.log. Paquet final reconstruit par Docker en 94 s, ui013.log |
| Python, version non relevée | python -B -m unittest discover -s DOSSIER, quatre codes 0 en 012 | 0 / inconnus. 3 + 12 + 4 + 4 dans tools, .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts. python012-1 à 4.log, scripts inchangés |
| OpenAPI Generator 7.28.0 | Deux sorties api010/finalA et finalB comparées au client en 012, sonde Node 0 | 34 fichiers identiques, quatre erreurs TS2741 attendues sans ifMatch, zéro avec. Pas de nouvelle génération ni de requêtes HTTP de 043. Avertissements IDE B10 |
| Playwright 1.66.1 Chromium | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, unique passage ui13, 0 | 0 échec, aucune instabilité ni omission, 31 succès en 22,8 s. ui013.log, iac-ui-0bbd7c26b734/results.json, html/index.html et 31 traces. Retrait des conteneurs, images et réseau attesté |
| IntelliJ Project Default, plugins 263.9005.84 | Inspect Code Whole project avec tests, code IDE inconnu, comparaison 012 code 0 | Échec qualité. Ancien export, 1 erreur, 436 avertissements, trois faibles. Compteurs finaux inconnus |

Notifications externes. Le partage de classes limité après extension du chemin bootstrap vient de la JVM. Le préfixe NativeCommandError de PowerShell correspond au flux de progression Docker dès la construction, sans échec final. Gradle 9.9.4 rapporte une dépréciation sur :quarkusDev (build/reports/problems/problems-report.html de 18 h 31). La lecture par javap -p -c de io.quarkus.gradle.tasks.QuarkusDev, dans gradle-application-plugin-3.40.2.jar, retrouve l’appel Project.getProperties à l’offset 399. Suivre la compatibilité du plugin avant Gradle 10. Aucun appel de ce type dans les scripts Gradle du projet, aucune alerte correspondante au build --warning-mode all.

## Inspection et rapprochement

[040](../../cycles/012/task-040.md) valide le périmètre initial B18. Projet temurin-25, langage et compilation Java 21, indexation achevée à 16 h 34. Whole project avec tests de 17 h 31 min 25 à 17 h 33 min 02. Les 49 empreintes XML de ide010/export, dont .descriptions.xml, concordent avec ide012/summary.json. Les 157 chemins incluent les 121 initiaux, 93 avec problèmes XML, 64 silencieux sans preuve individuelle. 268 correspondances normalisées avec la volée selon comparison.json et summary.json. Empreintes du profil local a8c3a0f7 et HEAD e52b2c3d distinctes, différence customHeadersEnabled préservée. Témoins witness012, quatre erreurs XML et un avertissement faible sur Idempotency-Kye puis zéro. Les témoins ne prouvent pas l’identité des profils.

Le champ scopeXML recense 436 avertissements dont 264 variables HTTP, 35 symboles JS dont deux tests remplacés, 113 unused declaration, 23 unused et un SameReturnValue (GatewayTestResource.java:14). Les trois faibles concernent getState. L’erreur XML porte sur actor_id. La fonction hashtextextended est signalée à la volée seulement. Examiner à part les 322 TYPO et 14 GRAMMAR_ERROR, dont des termes métier et en-têtes générés. Les compteurs du dépôt entier incluent des fichiers étrangers et ne décrivent pas la story. B08, B09, les en-têtes de 050 et les identités de 054 ont une contre-preuve antérieure, sans réouverture.

Les empreintes montrent huit modifications applicatives depuis la photographie. Deux tests supplémentaires, LocalBindingTest et AuditLogTest, portent le delta à dix, détaillé dans ide012/delta013.json. Les autres écarts de l’inventaire historique concernent le registre 012 et le renommage de l’exemple 050. get_file_problems errorsOnly=false donne dix listes vides. **P0 mutualisé** pour 044, 059, 060, 061 et 062, obtenir un nouvel export Inspect Code après indexation sur le projet complet avec tests, profil versionné, fichiers et empreintes de l’état final et sévérités faibles incluses. Le dossier ide012/export-final demandé est absent. Ne pas modifier le profil utilisateur, masquer les règles ou retoucher les sources générées.

Les corrections de 051, 052, 053 et 055 sont conservées, avec réserves sur les usages Java, exports et exemples HTTP. Les refus de 059 et la restriction de l’écoute hôte de 060 sont maintenus (contrôle Windows 012 sur 127.0.0.1, pas de nouvelle mesure hôte). Aucun élargissement de mandat à ces tâches.

## Navigation et accessibilité

Playwright 1.66.1, Chromium, pile isolée retirée après l’unique exécution. Les lecteurs ont vérifié le rendu et les interactions enregistrés dans les traces. Aucun parcours essentiel en échec ou bloqué. Racine des preuves sous build/validation/iac-ui-0bbd7c26b734/artifacts.

| Écran, état et saisie | Étapes et résultat attendu | Observation et preuve |
| --- | --- | --- |
| Détail 1280 × 720 au pointeur | Deux projets, deux actions, modifier, lier et recharger | Vérifié. UUID et IN_PROGRESS conservés après resélection, Confirm Link puis recharge dans workflow*13975*, gxia@4937 et 4965 |
| Brouillon 390 × 844 au pointeur | Refuser le changement puis accepter vers B | Vérifié. Draft et A actif conservés puis B vide. Un seul POST sur B. Actions distinctes après rechargement, workflow*e6af5* |
| Édition 320 × 800 au clavier | Tab, Entrée sur le projet, deux Tab vers Edit Project puis Entrée. Name puis trois Tab vers Cancel Project Edit et Entrée | Vérifié. Retour au déclencheur avec contour visible de 2 px. Projet simulé, ui-Edit-Project*, appels 1371 et 1379 |
| Survol actif, 320 et 1280 px | Mesurer Edit Project au repos puis après transition, seuil AA 4,5 | Vérifié. Texte #0f62fe sur blanc 5,00174. Survol #e5edff 4,26084 puis #f0f5ff 4,57541. 104 × 48 sans troncature. color013/before.json, after.json et PNG Chromium 161. node build/validation/color013/probe.mjs, modes before, red et after, sorties 0, 1 attendu et 0 |
| Lien 320 × 800 au clavier | Tab puis Entrée sur Alpha, quatre Tab et Entrée sur Edit Review, quatre Tab et Entrée, annuler puis rouvrir, sélectionner Beta par flèche | Vérifié. Retour au déclencheur, Maj+Tab vers Save Action. Au 403 simulé, alerte focalisée et sélection conservée. Six Tab et Entrée, 204 réel, focus Create New Action puis Tab vers Action Title et Maj+Tab vers Edit Review. ui-link-an-action* |
| Réponse perdue et conflit | À 320 px couper le 204 puis rejouer. Deux sessions sur une même action, résoudre par décision explicite | Vérifié. Confirmation seulement après rejeu, brouillon conservé sur 412. ui.test.ts:58,535,664. La commande locator.press peut déplacer le focus |
| Action liée, identifiants longs | Largeurs 320, 390, 768 et 1440 × 900, texte CSS 100 et 200 % | Vérifié sans débordement horizontal ni troncature des éléments mesurés. ui.test.ts:766 |

Les parcours de persistance utilisent PostgreSQL. Six pièces axe 4.14.1 décodées depuis results.json, zéro violation et zéro contrôle incomplet. Liste vide simulée à 320 × 800 et 1440 × 900, détail après création réelle à 1280 × 720, puis panneau de liaison, refus et succès à 320 × 800. Historique par panneau non applicable, sélection à refaire après recharge. Restent manuels les annonces au lecteur d’écran, le zoom natif, le tactile, le double clic physique, les confirmations natives par Échap et le masquage du focus dans les autres états. Aucune certification WCAG.

## Avis indépendants et reçus

[Registre](missions.json) et [cycle 013](../../cycles/013/missions.json). Missions de lecture sur la révision indiquée, validées par python tools/workflow.py --missions avant lancement et avant verdict. Objectifs et résultats détaillés ci-dessus. Contextes neufs sans historique, puis reprise des deux lecteurs UI. Outils Git, PowerShell, Python, consultation des sources, rapports, traces et analyse javap du plugin. Horaires locaux approximatifs, plafond individuel trois minutes, durées fines, modèles et coûts non exposés. Aucun fichier produit confié aux relecteurs.

- 18 h 41–42, perimetre et metier, cartographie et critères. 18 h 42–47, navigation et accessibilite, architecture et regression, robustesse et securite, performance. 18 h 47–48, couverture et oracles des scénarios restants.
- 18 h 48–50, statique et nonfunctional défavorables sur l’IDE. qa_execution confiée à ui13 dans le registre du cycle, contrôles généraux coordonnés par le parent. Écart de procédure déclaré par statique qui a répété depuis web npm.cmd run check (tsc --noEmit) et npm.cmd run lint (sans --fix), codes 0, malgré la demande de réutiliser les contrôles. Aucun changement détecté au contrôle Git ni au contrôle inverse du patch, incident remonté au parent. Aucun test, build ou passage UI répété pendant l’audit. 18 h 49–50, navigation4 et accessibilite4 sur les preuves réelles, avis favorables sur les étapes couvertes. Vague 5 sans objet.
- 18 h 50–51, trace confirme la matrice fonctionnelle et la récurrence des blocages IDE, persistance et HTTP depuis 011 et 012. governance défavorable au GO pour l’écart au mandat de réutilisation. Les deux sorties surnuméraires sont écartées et les exécutions produit suspendues. Les auteurs et relecteurs de 061 et 062 sont distincts. Aucune exposition ni intervention externe signalée. Les registres sont déclaratifs. Coûts, appels et durées exactes ne sont pas certifiés. Seconde tentative selon les seuils du cycle, aucune boucle lancée.
- Décision humaine sur la procédure, sans tâche de correction produit. Faire examiner par le responsable la répétition des deux commandes sans écriture et prévoir pour une prochaine validation une mission limitée explicitement à la lecture des rapports. Conserver les preuves originales et contrôler l’absence de mutation. L’écart demeure dans l’historique de cette exécution.
- 18 h 51–52, synthese recommande NO GO et une seule inspection globale mutualisée. Le coordinateur confirme sur les XML Gradle et Checkstyle, les compteurs Chromium, les empreintes des fichiers et l’absence d’export final. Les fiches M37 et M38 documentent seulement la condition de clôture restante, sans dupliquer l’acquisition IDE commune portée en B11.

## Planification et contrôle strict

Vers 18 h 52–53, planification confirme les attributions et les prérequis. Les 24 exemples existants sont conservés sans requête. [L’exemple 043](../../story/task-043-examples.http) illustre le PATCH projet avec ETag, refus 428, succès et conflit 409. Les trois autres mutations sont à vérifier séparément selon 043, ligne 27, sur cible isolée. Qualifier les variables et getState sur copie en 057 et 058. La vérification des exemples et signatures reste statique.

Le contrôle initial associe les dix fiches aux tâches existantes. Aucune création, aucun changement de prompt, aucun exemple supplémentaire ni renommage. Aucune résolution déclarée par la conversion.

| Constat | Tâche | Décision | Prérequis | Responsable et relecture |
| --- | --- | --- | --- | --- |
| B10 | 043 | Réemploi | 040 terminée | fix_contrat et qa_regression |
| B11 | 044 | Réemploi | 040 terminée | fix_interface et qa_statique |
| B12 | 045 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| B13 | 046 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| B14 | 047 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B15 | 048 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B19 | 057 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| B20 | 058 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| M37 | 061 | Réemploi | Aucun | fix_backend et qa_robustesse |
| M38 | 062 | Réemploi | Aucun | fix_accessibilite et qa_accessibilite |

Première tâche disponible selon le plan, [043](../../story/task-043.md), qualification des exports publics du client généré. La reprise reste conditionnée à de nouvelles preuves. Le contrôle IDE commun est prioritaire. Pour 061 et 062, joindre la preuve IDE sans répéter les correctifs. Reprise ciblée sur mandat uniquement, `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/20261221-184124-a9341fc/B10.md`.

`python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-184124-a9341fc/index.md --strict` renvoie 0. Ordre des dix fiches, 043, 044, 045, 046, 047, 048, 057, 058, 061, 062. Suivent dans ce contrôle les six prompts encore ouverts hors tableau, 051, 052, 053, 055, 059, 060. Prochain numéro 063.

`python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` renvoie 0 après lecture complète de sa sortie. Ordre global du plan et disponibilité mécanique, 043, 044, 045, 046, 047, 048, 051, 052, 057, 058, 059, 060, 061, 053, 055, 062. Le plan global tient compte de la priorité de tous les prompts. Aucun cycle ni correction lancé.

Contrôle Git final, HEAD et index inchangés, application du patch inverse à blanc réussie. Seules écritures de cette mission, douze fichiers de cette édition. Aucun changement de branche, commit, mise en ligne ou nettoyage.


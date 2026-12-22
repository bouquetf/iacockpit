# Story 001 - Audit UI du cycle 019 - NO GO

Les six critères métier sont étayés sur les scénarios couverts, avec 37 succès Chromium en 019. Le seuil de zéro avertissement brut reste dépassé. Les deux inspections par lot partagent 21 alertes Java sur des usages indirects ou intentionnels. OpenAPI Generator avertit toujours sur le support bêta 3.1.

- Cause stable : ide.profile.coverage
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : api.client.generation-source

Le blocage est partiellement externe.

Pour lever les contrôles, obtenir du propriétaire de l’environnement une analyse des différences entre moteur interactif et ligne de commande et une solution de reconnaissance des usages de framework à règles constantes. Demander un moteur compatible OpenAPI 3.1 sans avertissement. Les archives de validation ne sont pas modifiables dans ce mandat. Les sondes demandées en 018 ont été réalisées. Aucune nouvelle correction locale indispensable et justifiée identifiée. Préserver les déclarations utilisées, les seuils et les sélections HTTP. La première tâche dans le graphe est [047](../../story/task-047.md), pour isoler la reconnaissance des injections de test. Comparer à profil constant deux champs de même type sur copie, l’un injecté par Quarkus et l’autre témoin non injecté. Relever les identifiants et lignes avant et après restauration. Comparer aussi les paramètres effectifs des points d’entrée au poste actif avec son propriétaire.

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B14](B14.md) | P1 | contrôle bloqué | fix_backend | Aucune | Qualifier les usages de test |
| [B15](B15.md) | P1 | contrôle bloqué | fix_backend | Aucune | Vérifier les usages applicatifs |
| [M29](M29.md) | P1 | contrôle bloqué | fix_backend | Aucune | Préserver le rejet des révisions mal formées |
| [M30](M30.md) | P1 | contrôle bloqué | fix_contrat | Aucune | Conserver la parité du client sans avertissement |
| [M35](M35.md) | P1 | contrôle bloqué | fix_droits | Aucune | Conserver le refus par défaut |
| [M36](M36.md) | P1 | contrôle bloqué | fix_backend | Aucune | Confirmer le confinement local |
| [M37](M37.md) | P1 | contrôle bloqué | fix_backend | Aucune | Préserver la conformité du journal |
| [M33](M33.md) | P2 | contrôle bloqué | fix_backend | Aucune | Préserver les tests de liens et de planification |

Le 22 décembre 2026 à 00 h 36, F:/work/Current/dev/iacockpit, story/001-projets-actions. Base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 et travail local. [Story](../../story.md), [règles du cycle](../../cycles/019/qualite.md), [suivi](../../cycles/019/suivi.md), [audit précédent](../20261222-001025-a9341fc/index.md).

Les sections techniques reprennent les preuves de 018 applicables au contenu inchangé. Aucun delta produit 019.

## Périmètre et reproductibilité

Avant écriture, git status --short --untracked-files=all donne 436 entrées dont deux ajouts indexés (.idea/db-forest-config.xml et jpa.xml), 75 modifications, 13 suppressions documentaires avec homologues terminés et 346 nouveaux fichiers. git diff --cached, git diff et git diff depuis la base (545 fichiers), comparaisons statistiques et empreintes sans conversion de texte. Profil Project_Default.xml modifié extérieurement. Ni l’index ni les paramètres IDE ne sont touchés. Hors attribution, plan, spécifications, autres stories, ADR, guide workflow et outillage transversal.

Le passage de master à HEAD ajoute 507 fichiers et en modifie 21. Inclure les sources, migrations, tests, client généré, scripts, sqldialects.xml, guide technique et exemples de 001 dont la correction autorisée de 002 en 014 et les profils HTTP synthétiques de 017. Le patch cumulatif build/validation/correctifs001-018.patch contient 45 fichiers, SHA-256 5C33B0DD96FA827672345D9862EDCDA6591BBCD0B9AEF285D4A08315E19D1910. Conserver les huit nouveaux fichiers src et web, notamment IfMatch.java importé par ActionResource:15 et ProjectResource:24, les trois nouveaux tests Java, les trois tests web et le README généré. Un simple diff Git les omet. Seule la procédure du guide change en 018.

## Matrice métier

| Critère | Action, risque et résultat obtenu | Preuve |
| --- | --- | --- |
| C1 saisir et modifier | Deux projets avec actions, édition puis rechargement et resélection. Nom blanc rejeté avant envoi | ProjectList.tsx:24–39, ProjectEditor.tsx:78–82, workflow.test.ts:39–119,209,343 |
| C2 identité et planification | UUID et état conservés après édition. Échéance modifiée séparément | ActionService.java:149–154, workflow.test.ts:343–420, ActionResourceTest.java:883–912 |
| C3 relier | Ajouter une référence au second projet, une seule occurrence du même UUID, projet principal conservé | ActionForm.tsx:145–162, ActionService.java:204–225, workflow.test.ts:421–440 |
| C4 autoriser et tracer | Droits avant restitution, refus sans données sensibles, acteur, date, objet et valeurs dans la transaction | SecurityGateway.java:21–25, DefaultGatewayTest.java:68–113, AuditLog.java:12–36, ActionResourceTest.java:593–630,679–713 |
| C5 rejouer et protéger | Rejeu du 204 avec même clé et révision, un incrément. Écritures concurrentes 204 et 412 avec audit unique, 409 si contenu divergent | IdempotencyService.java:43–55, ui.test.ts:535–590, ActionResourceTest.java:131–206,287–321 |
| C6 attendre confirmation | Après refus ou réponse perdue, saisie conservée puis succès confirmé au rejeu | ActionForm.tsx:132–138,158–166, ui.test.ts:535–590,809–843 |

## Conception et compatibilité

- SRP, KISS et DRY. IfMatch.java:12–21 concentre le décodage. La comparaison et la traduction HTTP de la révision se répètent dans ActionService.java:117,212,238 et ProjectService.java:89. Toute mutualisation facultative doit conserver le rejeu avant comparaison et le contrôle concurrent spécifique.
- OCP, LSP, ISP et DIP. SecurityGateway.java:11–25 injecte le fournisseur d’acteur et une politique à une méthode, substituable dans GatewayTest.java:22,34. La dépendance HTTP des services limite leur réutilisation. YAGNI, aucune abstraction de plus justifiée. ProjectEditor.tsx:6–11 et ActionForm.tsx:40–43 reflètent ProjectStatus et ActionState, serveur décisionnaire. Tester la concordance lors d’une extension.
- Aucun client antérieur dans master. Quatre préconditions ifMatch obligatoires dans le client, 400 malformé, 428 absent, 412 périmé. Une clé historique sans acteur reste réservée avec 404 vide, ProjectResourceTest.java:95–106. Ligne insérée après migration, montée de version sur une base remplie non démontrée.
- Revue linguistique ciblée des ajouts src et web et des exemples techniques du guide, sans nouvel écart identifié. Anciennes révisions en français conservées. Pas de relecture exhaustive de chaque ligne ni de modification d’historique.

## Inspections du 22 décembre à 00 h 05 min 45

Project Default sur le projet entier avec tests, confirmé par le propriétaire. IntelliJ 2026.3.2, plugins JUnit et JavaScript 263.9005.84. Les preuves sont sous build/validation/ide018, 17 XML dans export, summary.json, comparison.json, all-alerts.json et by-path.json. Code de sortie interactif inconnu. Le SHA-256 du profil actif commence par a8c3a0f7 et celui de HEAD par e52b2c3d. Écart de configuration HTTP conservé. SDK, fin d’indexation et équivalence au profil versionné non attestés indépendamment. Aucun fichier plus récent dans le sous-ensemble suivi par summary au moment du relevé. Les nouveaux rapports ne font pas partie de cet export.

| Périmètre | Erreurs | Avertissements | Faibles |
| --- | --- | --- | --- |
| Java applicatif | 0 | 55 | 0 |
| Java tests | 0 | 81 | 0 |
| Web, scripts, exemples et environnement HTTP de 001 | 0 | 0 | 0 |
| Liens historiques de la story | 0 | 40 | 0 |
| Copies .agents et ia des skills | 2 | 8 | 34 |
| openapitools.json racine | 0 | 4 | 0 |
| docs/workflow-dev.html | 0 | 0 | 3 |
| Projet entier | 2 | 188 | 37 |

- comparison.json couvre 200 chemins dont 107 avec XML, 136 avertissements. Le sous-ensemble scopeXML de 157 chemins, dont 71 avec XML, en compte 132. Ne pas additionner. Diagnostic linguistique du projet distinct, 55 747 TYPO, 64 GRAMMAR_ERROR et 53 STYLE_SUGGESTION.
- Les 136 avertissements Java de 31 fichiers incluent 115 dans .xml sans identifiant (69 tests et 46 production), 20 dans unused.xml (11 et 9) et SameReturnValue sur GatewayTestResource:14. La lecture des 115 balises problem_class de ide018/export/.xml confirme le libellé unused declaration avec attribut id vide pour 81 méthodes, 25 classes et neuf champs. Le propriétaire situe ActionResourceTest dans cette rubrique. Le libellé ne fournit pas l’identifiant technique manquant. Cases JUnit cochées sur la capture décrite au suivi. Les 31 fichiers vierges à la volée dans ide017/java.json ne remplacent pas le lot. Des 141 alertes de 016 et 017, cinq instanciations de classes de tests ne remontent plus. Aucune suppression de membre déduite.
- Avec les liens historiques, 176 avertissements contre 174 en 017. link-targets.json confirme 40 références dans 24 rapports vers 21 anciens noms dont les homologues terminés existent. Préserver les historiques. Transmettre les alertes extérieures aux propriétaires concernés, dont les deux erreurs de résolution de default dans talk-deck/templates/theme.css. Le rapport Playwright antérieur existe encore. L’absence de diagnostic dans ce lot ne démontre pas une correction.
- B19/057 validé sur les chemins finaux. De 264 avertissements en 016 puis neuf en 017 à zéro en 018. Les 24 sélections correspondent aux exemples, ide018/http-selected.json et ide017/httpfinal.json. Sur copies, 264 sans sélection, zéro avec sélection, 49 après retrait de baseUrl puis zéro restauré. [Reçu 057](../../cycles/018/task-057.md), contrôles env018/run.py et verify.py avec python -B, codes 0. Aucune requête HTTP envoyée.
- M30/052, la dérive de trois fichiers de verify052/local.diff disparaît avec le contrat du JAR. Le navigateur conserve son origine, web/src/api.ts:4. Les deux générations donnent 35 fichiers conformes, le README explique le décompte supérieur au prompt initial. Dérive volontaire de ProjectDTO détectée et serveur explicite préservé. Les gardes du guide sont prouvées séparément à 0, 32767 et 30185 caractères sur destination existante et vierge, generation018/guard-negative.log et positive/guards.log. Pas de nouvelle génération intégrale après leur ajout. ide018/guide.json vierge. Le WARN bêta reste bloquant.
- B10, M31, M39, M40, B13 et B18 ne sont pas rouverts. Les corrections antérieures gardent leurs preuves propres. L’export du profil local ne remplace pas un contrôle du profil versionné.

## Contre-épreuve du 22 décembre, cycle 019

[Reçu 047](../../cycles/019/task-047.md), build/validation/inspect019/retry. Premier essai non retenu après délais TypeScript et conflit de module Python. Deux commandes inspect.bat -v2 sur copie isolée de 947 fichiers, 932 chemins rapportés par passage et 57 Java couverts. Codes 0, IU-263.9005.84, Temurin 21, JUnit, CDI, Quarkus et JPA chargés, import Gradle et indexation terminés selon log/idea.log et log/indexing-diagnostic. Profil de HEAD e52b2c3dcb2a2136d349f1c2e8fea99f57e85e0813c690062475f5781dac8ed4. Aucun écart du manifeste après restauration. Seul le profil diffère du projet actif sur les fichiers comparés.

| Inspection | Erreurs | Avertissements | Faibles | Portée et preuve |
| --- | --- | --- | --- | --- |
| Témoin privé ActionResourceTest:920 | 0 | 54 | 0 | Java, deux alertes supplémentaires unused et EmptyMethod, diff-negative.json |
| Copie restaurée | 0 | 52 | 0 | Java, 40 en production et 12 en test, java-restored.json |
| Copie restaurée | 2 | 881 | 58 | Ensemble hors linguistique, dont web 34 avertissements et 25 faibles, docs 775 et un faible, report.json |
| À la volée | 0 | 0 | 0 | Projet actif, 57 sources Java, errorsOnly false, java019.json, sortie interactive inconnue |

Les 115 alertes sans identifiant du lot actif sont absentes sur copie. Les 20 unused et SameReturnValue restent identiques. Les 31 alertes supplémentaires JpaDataSourceORMInspection proviennent de la copie sans configuration privée de persistance. Les deux ensembles ne s’additionnent pas. Les douze alertes de tests communes portent sur dix champs injectés, une constante citée dans CsvSource et le retour fixe de la ressource de contrôle. Les neuf alertes de production communes concernent les six champs persistés et trois getters Jackson. Voir framework018/result.txt et orm.txt, junit018/report.json, [048](../../cycles/019/task-048.md). Les diagnostics initiaux de 047 sont absents, le seuil courant reste en échec.

La copie sans node_modules ni sélections HTTP locales produit notamment 264 alertes de variables et 511 liens Markdown non résolus. Ce contexte ne reproduit pas l’environnement installé. Il ne permet ni de rouvrir 057 ni de certifier la couverture complète du profil versionné sur l’environnement actif. Les réglages effectifs du moteur sur le poste restent à confronter à la copie. Le témoin confirme le fonctionnement local de deux règles sans expliquer les écarts entre modes.

## Contrôles sur a9341fc avec travail local

Commandes depuis la racine, journaux sous build/validation. Preuves du parent et [reçus 018](../../cycles/018/suivi.md) et [019](../../cycles/019/suivi.md), sans nouvelle exécution par les relecteurs. Les chiffres de diagnostics se rapportent aux journaux conservés.

| Outil, méthode et version | Résultat et preuve | Erreurs et avertissements |
| --- | --- | --- |
| Java 21 et Gradle 9.9.4, `.\gradlew.bat build --warning-mode all` | 0 en 8 s, build018.log:22–56. 17 tâches à jour sur 18 dont compileJava, compileTestJava, test et packaging. 13 suites, 98 tests réutilisés, aucun échec ni omission. IntegrationTest et NativeTest sans source | 0 et 0 projet |
| Checkstyle 10.26.1, checkstyleMain et checkstyleTest via build | 0, à jour. build/reports/checkstyle/main.xml et test.xml, 39 et 18 fichiers | 0 et 0 |
| Node 24, TypeScript 5.9.3 et ESLint 10.17.0, `npm.cmd --prefix web ci` hors ligne, puis `run check` et `run lint` avec même préfixe | 0 sur A et B, generation018/final/codes.log et journaux associés. ESLint avec seuil zéro, généré hors lint | 0 et 0 sur les deux copies finales |
| Vitest 4.1.12 et Vite 7.3.8, même préfixe avec `test` puis `run build` | 0 par commande sur A et B, 74 succès sur neuf fichiers par copie. Premières préparations bloquées par verrou manquant puis EPERM, reprises réussies | 0 et 0 en fin de passe |
| OpenAPI Generator 7.28.0, `npm.cmd --prefix web run generate:api` sur deux copies | 0 par copie, generation018/final/compare.log, A-run-generate-api.log:5 et B-run-generate-api.log:5 | 0 erreur, WARN sur le support bêta 3.1 dans chaque génération |
| Playwright 1.66.1, `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` | 0, unique exécution ui19, ui019.log:284–298. 37 succès en 29,237 s, zéro ignoré ou instable. Pile, réseau et images retirés | 0 erreur et 0 avertissement produit relevés |
| Python, version inconnue, `python -B -m unittest discover -s DOSSIER` | quatre codes 0 en 012, python012-1 à 4.log, 23 tests inchangés de tools, story-loop-fr et deux copies story-docs | 0 erreur, avertissements inconnus |
| IntelliJ, Inspect Code et diagnostics à la volée | Sortie interactive inconnue, seuil en échec, détail ci-dessus | Projet entier 2 erreurs, 188 avertissements et 37 faibles |

## Exigences non fonctionnelles

Pas de fichier non-fonctionnel.md propre à la story. Conservation des critères du cycle. Les volumes, latences et objectifs de reprise sans seuil fixé restent exploratoires.

| Famille | Observation et limites |
| --- | --- |
| Volume et supervision | ActionResourceTest.java:483–541, sur 1, 10 et 100 liens, deux requêtes préparées avec ou sans liens et une en cas de projet inaccessible. Le détail à froid représente environ deux GET, trois lectures SQL et une mémoire linéaire. Avant pagination, comparer p95 à chaud sur 1 000 et 10 000 actions. Surveiller pool, attente de verrou, mémoire, 409/412 et 5xx sans contenu utilisateur |
| Intégrité et reprise | PostgreSQL jetable, quatre migrations. Verrou par clé, audit obligatoire, insertion et rollback dans AuditLogTest.java:25–58. Pas de restauration de volume ni de mesure des délais. Caractériser une panne après flush avant sauvegarde de la clé, vérifier absence d’effet et reprise unique |
| Confidentialité | Écoute locale hors conteneur, refus avant rejeu, absence de description dans le journal mais titres présents. Protéger les réponses stockées comme les données métier. LocalBindingTest et DefaultGatewayTest.java:68–113. Pas de sondage de dépendances distant. Si droits distincts à l’avenir, tester la lecture de primaryProjectId après perte du droit sur le projet principal, ActionService.java:49–59 |
| Portabilité et maintenance | Build local prouvé, pas de preuve de clone propre ou de CI distante. Seuil IDE obligatoire en échec |
| Accessibilité | Chromium sur données isolées, preuves et limites ci-dessous |

## Risques secondaires hors critères figés

- Comme en 015 et 017, divergence d’appréciation de moyen à majeur sur ActionForm.tsx:116–120. Une nouvelle clé après perte d’un PATCH 200 peut conduire à un faux conflit 412. Le guide technique ligne 336 décrit le rejeu API à clé constante. La reprise UI avec une nouvelle clé ne démontre ni doublon à clé identique ni succès avant confirmation. Au backlog, laisser le serveur répondre 200, interrompre la réponse puis renvoyer le même corps et la même révision. Contrôler clé identique, 200 rejoué, une seule révision et un seul audit. Vérifier séparément le changement du brouillon et le focus après 403/412.
- Save Action ferme l’édition sans confirmer une cible de liaison choisie. Le guide ligne 121 distingue les deux opérations. Tester un PATCH sans POST puis la liaison explicite, ui.test.ts:443–460 couvrant l’ordre inverse. Un 202 hors contrat n’est pas couvert. Clarifier également le message au-delà de 255 points de code à la création, ProjectList.tsx:14,41,81. Aucun élargissement de la story.

## Navigation et accessibilité

Chromium isolé, build/validation/iac-ui-37610c23517b, results.json, html/index.html et 37 traces. Les preuves relues ne révèlent pas d’obstacle bloquant. Les étapes ci-dessous ont obtenu le résultat attendu dans les limites indiquées.

| Écran, état et saisie | Étapes et observations | Preuve |
| --- | --- | --- |
| Liste et détail, 1280 × 720, pointeur | Créer deux projets et deux actions, modifier, lier et recharger. UUID et états retrouvés après resélection explicite | workflow.test.ts:343–440, trace 13975 |
| Brouillon, 390 × 844, pointeur | Refuser le changement de projet et conserver le brouillon, accepter ensuite, créer dans Beta puis vérifier l’isolement après actualisation | workflow.test.ts:285–341, trace e6af5 |
| Création et édition, clavier | Refus des noms blancs, erreur associée, ancien nom blanc remplacé à l’écran par UUID. Limite de 255 points de code. Focus rendu après annulation, contour plein de 2 px et contraste de Edit Project au moins 4,5 pour 1 | workflow.test.ts:39–119,209, ui.test.ts:178–218 |
| Liaison, 320 × 800, clavier | Depuis le chargement, Tab et Entrée jusqu’à Edit Review puis au panneau. Cancel rend le focus, Maj+Tab revient à Save Action. Flèche bas choisit Beta, refus 403 simulé vers l’alerte, cible conservée. Reprise 204, focus vers Create New Action puis Tab vers Action Title | ui.test.ts:464–533 et trace ui-link-an-action-at-320px |
| Listes vides simulées et détail réel | Six pièces axe avec zéro violation et zéro contrôle incomplet sur listes à 320 et 1440 px, détail, panneau, refus et succès. Identifiants longs redistribués avec texte CSS à 200 % | results.json:322–324,447–449,532–534,937–949,1114–1138 |

Aucune nouvelle session interactive après retrait de la pile. Rapport HTML localisé sans rendu interactif. Le test à 1280 × 800 dans accessibility.test.ts:69-81 prend une capture sans assertion de débordement. Le 403 de liaison est simulé. La reprise du détail utilise un focus injecté (ui.test.ts:300). Vérifier manuellement ce chemin, les annonces au lecteur d’écran, zoom natif, focus non masqué, tactile, liaison au pointeur à 390 px, double clic et restauration automatique de la sélection. Le panneau est une région, comportement modal non exigé. Aucune certification WCAG.

## Registre et avis

[Mandat](mandat.md), [missions](missions.json), [registre parent](../../cycles/019/missions.json). Lecteurs indépendants en contexte vierge, sauf reprise des préparations UI par les mêmes agents. Aucun changement de sources ou de tests, aucune commande de build répétée. Horaires locaux approximatifs, plafond deux minutes cumulées par mission de lecture. Coûts et modèle détaillé inconnus, droits déclaratifs. Précontrôle des registres par python tools/workflow.py --missions. Fichiers et journaux locaux seulement. Les identifiants locaux sont v19 suivis du nom du rôle sans le préfixe qa_.

- 00 h 37 à 00 h 38, perimetre et metier cartographient les changements et les six critères. Risque d’omission de IfMatch et des tests hors Git. Le test E2E ne relit pas le projet principal après liaison.
- 00 h 38 à 00 h 41, regression confirme la compatibilité dans les limites de la migration simulée et le WARN de M30. architecture relève la comparaison nullable répétée, robustesse le risque du PATCH. securite confirme le refus par défaut et le champ injecté utilisé dans DefaultGatewayTest:56,59. performance distingue les budgets SQL mesurés des estimations mémoire. navigation et accessibilite préparent les parcours en deux lots en raison du nombre de places.
- 00 h 41 à 00 h 42, couverture confirme la matrice, distingue les simulations du stockage réel et propose un contrôle du double clic et du PATCH perdu.
- 00 h 42 à 00 h 44, statique et nonfunctional confirment les seuils et limites. execution relit les preuves du passage unique de ui19 (qa_execution parent, 00 h 24 à 00 h 27). Le coordinateur recompte les XML JUnit et les journaux Python et rapproche les annotations. Le rapprochement des annotations de src/test/java avec les lignes unused de ide018/all-alerts.json et inspect019/retry/java-restored.json donne cinq champs @InjectSpy sur cinq et cinq @InjectMock sur cinq signalés comme non affectés, contre zéro sur douze @Inject. Comparer ActionResourceTest:120-124,648-658 et ActorTestResource:12. La corrélation ne prouve pas une cause unique. En complément facultatif, comparer sur copie un champ témoin non injecté et la reconnaissance de @InjectSpy, sans changer le profil. Cette sonde de diagnostic ne lèverait pas le seuil à elle seule.
- 00 h 43 à 00 h 45, navigation et accessibilite reprennent les résultats, le HTML et les traces. Navigation confirme le bouton de création de 48 px sur la référence 390, les quatre largeurs de listes vides simulées et l’isolation des brouillons au pointeur. Vague 5 sans objet.
- Accessibilité confirme le contraste de Edit Project (5,00 au repos et 4,58 au survol pour 1), la trace de liaison au clavier et les six rapports axe. L’agrandissement de chaque texte et l’absence complète de masquage n’ont pas été établis.
- Les missions sont préenregistrées par vague. Dans chaque vague le lancement effectif dépend des places disponibles. Deux tentatives sans place ont été reprises sans substitution, pour securite et accessibilite. Les validations des registres renvoient 0. Empreinte SHA-256 de la concaténation des SHA-256 binaires des 45 fichiers en ordre du patch inchangée, cd75802b578fa94e23a84ff55ebf707d4eaa90bd4f99cdd6b0bf51cfbca85141.
- 00 h 44 à 00 h 45, trace confirme C1 à C6, le passage de 141 à 136 alertes Java de 017 à 018 et leur persistance partielle sur copie 019. Pas de dérive produit. Les 23 tests Python sont historiques. Le renommage mobile spécifique reste exploratoire.
- governance confirme inspect19 et son relecteur distinct r4719. Réserve mineure sur la chronologie de préenregistrement du registre parent. ui19, inscrit après audit19 et summary19, a en fait exécuté le contrôle en préparation de 00 h 24 min 22 à 00 h 26 min 56 avant cet audit commencé à 00 h 36. Le journal ui019.log:126 mentionne le téléchargement de Gradle 9.9.4. Aucune exposition sensible relevée dans les éléments consultés. Deuxième tentative sur deux, aucune reprise automatique.
- 00 h 45 à 00 h 46, synthese recommande NO GO P1, confirmé après contrôle des empreintes. Blocage partiellement externe. Les sondes isolées sur injections et la comparaison de configuration restent possibles. Le générateur 3.1 sans WARN reste un prérequis externe. Aucun rôle obligatoire remplacé par le coordinateur. Ses passes locales se limitent à la lecture des sources et rapports, aux rapprochements, au contrôle de cohérence et à la rédaction.

## Conversion des fiches

| Constat | Tâche réemployée | Prérequis | Responsable et relecteur |
| --- | --- | --- | --- |
| B14 | 047 | 040 terminée | fix_backend et qa_statique |
| B15 | 048 | 040 terminée | fix_backend et qa_statique |
| M29 | 051 | Aucun | fix_backend et qa_robustesse |
| M30 | 052 | Aucun | fix_contrat et qa_regression |
| M35 | 059 | Aucun | fix_droits et qa_securite |
| M36 | 060 | Aucun | fix_backend et qa_securite |
| M37 | 061 | Aucun | fix_backend et qa_robustesse |
| M33 | 055 | Aucun | fix_backend et qa_couverture |

Les huit prompts restent liés à leurs fiches historiques. Les quatre contrôles transversaux M29, M33, M35 et M36 sont explicités pour le suivi des tâches ouvertes. Comme M37, ils relèvent des diagnostics déjà comptés dans B14 ou B15. Les références du code actuel priment sur les hypothèses initiales des prompts, notamment IfMatch.parseRevision(String) de type long, AuditLog.id de type Integer et les 35 fichiers du SDK. Les exemples HTTP de 051 et 052 visent une origine synthétique, sans envoi.

Pour une reprise ultérieure autorisée après levée des prérequis, `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/20261222-003643-a9341fc/B14.md`. Aucune correction, nouvelle boucle, publication ou modification de l’index Git pendant cet audit.

De 00 h 46 à 00 h 47, qa_planification confirme les profils, les commandes, les exemples synthétiques et les huit réemplois. Les fiches B14 et B15 précisent la conservation des témoins antérieurs. La prochaine mesure de 047 concerne les champs injectés. Zéro création, aucune tâche antérieure modifiée. Les tâches disponibles dans le graphe sont 047, 048, 051, 052, 059, 060, 061 puis 055. Prochain numéro libre 065. Cette disponibilité ne lève pas les conditions de validation.

- Contrôle initial puis `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261222-003643-a9341fc/index.md --strict` avec code 0.
- `python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` avec code 0, ordre et profils concordants.
- Liens et profils locaux vérifiés. Écritures limitées à ce dossier, index Git et différences suivies inchangés.

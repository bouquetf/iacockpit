# Story 001 — Audit UI du cycle 014 — NO GO

21 décembre 2026 à partir de 20 h 02. F:/work/Current/dev/iacockpit, story/001-projets-actions. Base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec changements locaux. [Story](../../story.md), [seuils](../../cycles/014/qualite.md), [suivi](../../cycles/014/suivi.md), [audit précédent](../20261221-184124-a9341fc/index.md).

Les scénarios testés passent. La revue de C1 révèle toutefois un blocage de l’édition pour certains noms Unicode valides (M39). La reprise des inspections nécessite une intervention externe, mais la caractérisation de M39 est indépendante. Le seuil explicite de zéro erreur et zéro avertissement brut, faibles inclus, échoue. La qualification des usages de framework ne vaut pas dérogation. L’erreur JPA persiste sur le poste, la sélection des environnements HTTP est démontrée sur copie seulement et le service JavaScript isolé n’a pas terminé.

- Cause stable : ui.project.name-code-points
- Cause stable : ide.profile.coverage
- Cause stable : api.generated.inspections
- Cause stable : ide.persistence.resolution
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : ide.http.environment

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B10](B10.md) | P1 | contrôle bloqué | fix_contrat | Aucune | Vérifier le client après ajout des consommateurs |
| [B13](B13.md) | P1 | contrôle bloqué | fix_outillage | Aucune | Résoudre la colonne JPA dans le projet actif |
| [B14](B14.md) | P1 | contrôle bloqué | fix_backend | Aucune | Qualifier les usages JUnit et les injections |
| [B15](B15.md) | P1 | contrôle bloqué | fix_backend | Aucune | Qualifier les usages Java indirects |
| [B19](B19.md) | P1 | contrôle bloqué | fix_outillage | Aucune | Sélectionner les environnements de test |
| [M37](M37.md) | P1 | contrôle bloqué | fix_backend | Aucune | Valider le mapping du journal avec le profil complet |
| [M39](M39.md) | P1 | à corriger | fix_interface | Aucune | Modifier un projet dont le nom contient 128 à 255 caractères supplémentaires Unicode |

## Révision contrôlée

Branche, HEAD, merge-base master HEAD, status --short --untracked-files=all, diff --cached, diff local et diff 494158b. De master à HEAD, 528 fichiers dont 71 ajouts web, 34 générés et quatre références Playwright. Comparaison brute au travail local, 549 fichiers suivis. Seul .idea/db-forest-config.xml est indexé. Profil Project_Default.xml modifié extérieurement et préservé. Hors périmètre, changements documentaires locaux du plan, des autres stories, spécifications, ADR et guide workflow.

Correctifs de la story sous build/validation/correctifs001-014.patch, 25 fichiers, SHA-256 f3810ee74c152cc16e15f00bd14dd4d3efc1ecba3997d9b23389c3b182368c74. Le contrôle inverse à blanc réussit. Pour reproduire, inclure aussi les six fichiers hors suivi, IfMatch.java indispensable aux ressources, LocalBindingTest, ActionServiceTest, AuditLogTest, generation.test.mjs et generated-client-contract.test.ts. Les changements de code et tests consultés sont en anglais, sans revue linguistique exhaustive. Écarts historiques de langue signalés en 013 conservés sans réécriture.

## Inspection et rapprochement

IntelliJ Project Default, plugins 263.9005.84, indexation achevée à 18 h 54. Export projet complet avec tests de 19 h 14 min 50 à 19 h 17 min 10 dans build/validation/ide012/export-final. Les 21 empreintes XML concordent avec ide014/summary.json. Profil local a8c3a0f7 distinct du versionné e52b2c3d, différence customHeadersEnabled déjà signalée en 040. Comparer à profil identique avant décision.

| Photographie | Erreurs | Avertissements | Faibles | Portée et limites |
| --- | --- | --- | --- | --- |
| scopeXML | 1 | 420 | 3 | 157 chemins, dont 91 avec XML. 333 TYPO et 14 GRAMMAR_ERROR séparés |
| ide014/comparison.json | 1 | 438 | 3 | Périmètre élargi, 264 variables, 33 symboles JS, 55 Java principal et 86 Java test |
| État actuel | ≥ 1 à la volée | inconnu | inconnu | Changement de .idea/sqldialects.xml et de l’exemple 002, ajout de generated-client-contract.test.ts après export. Le chemin non terminé de 050 était déjà absent et son successeur concorde |

Le suivi de 047 précise que le comparateur usage014/verify.py prend 012 comme référence (79 avertissements, dont 67 absents sur copie). Sur 014, 86 dont 74 absents et douze communs. Les 18 avertissements du delta 059, 060 et 061 (6, 2 et 10) sont inclus, sans double comptage. Le contrôle des usages JS par TypeScript passe de 33 à zéro avec les onze nouveaux tests. Il faut encore mesurer JSUnusedGlobalSymbols. Sur copies, env014 confirme la sensibilité à baseUrl (264 puis zéro, 49 au retrait puis zéro) et sql014 détecte les symboles SQL fictifs. La sélection des environnements ne doit pas écraser le workspace. Vérifier dans Persistence la source de l’unité JPA de IdempotencyKey avant le prochain export global indexé. Le connecteur ne donne pas accès à cette association.

Les [reçus du cycle](../../cycles/014/suivi.md) confirment quatre clôtures antérieures à la conversion. B11/044, zéro diagnostic de code sur les tests de contrat. B12/045, suppression puis restauration sur copie de la description buildWeb, une alerte faible puis zéro (gradle014/comparison.json). B20/058, modification expressément autorisée de l’exemple terminé 002, trois alertes faibles puis zéro sur copie et à la volée, ETag conservé et 18 cas négatifs simulés. M38/062, aucune alerte de contraste et survol à 4,58 pour un minimum de 4,5. Écart de répétition 013 conservé dans son historique. Aucun lancement similaire par les relecteurs en 014.

## Matrice métier

| Critère et scénario | Attendu et observé | Preuve |
| --- | --- | --- |
| C1 saisir et modifier | Deux projets distincts, actions retrouvées après resélection | workflow.test.ts:95–173, ProjectDetail.tsx:85–125 |
| C2 identité et planification | UUID et état visibles après recharge, état distinct de la planification | workflow.test.ts:114–173, ActionResourceTest:882 et ActionServiceTest:43–71 |
| C3 relier depuis A vers B | Même action visible une fois, rattachement principal conservé | workflow.test.ts:174–191, ActionResourceTest:526–535 |
| C4 autoriser et tracer | Huit couples permis, six commandes rejouées par un tiers refusées avant mutation, sans données, Location ni ETag. Acteur, date, objet et changements journalisés dans la transaction | DefaultGatewayTest:46–132, DenyAllAuthorizationService:15–23, AuditService:17–22, ActionResourceTest:483,618,679 et AuditLogTest:25–58 |
| C5 rejouer et protéger la version | Après perte du 204, même clé et révision, un seul incrément. 409 sur contenu divergent, 428 sans précondition, 412 périmé sans écrasement. Sur révision 12, entrée mal formée refusée 400 puis 13 après succès | ui.test.ts:535–591, ProjectResourceTest:110–122,328, ActionResourceTest:287–321,575–593, proof43014/http.log. Un lien et un audit comptés en sql011.txt:2, aucun nouveau comptage SQL en 014 |
| C6 attendre confirmation | Brouillon conservé, pas de succès après perte, confirmation et focus après rejeu | action-form.test.tsx:72,175,206 et ui.test.ts:535,809 |

## Conception et compatibilité

- Responsabilité, simplicité et duplication. La lecture de conflit du projet dans ProjectEditor.tsx:48–55 ne passe pas par la purge de ProjectDetail.tsx:23–30. La conservation des clés diffère entre création, liaison et édition dans ActionForm.tsx:116–155. Deux points précis à tester avant toute mutualisation.
- Extension et substitution. ActionState.java:10–14 et ProjectStatus.java:9–14 imposent les transitions également proposées à l’écran. Garder la parité lors des évolutions. Les doublures de conflict.test.tsx:31–89 couvrent le 412 avec et sans corps.
- Interfaces et dépendances. ProjectDetail.tsx:8–11 et ActionForm.tsx:14–22 bornent les échanges, api.ts:1–10 concentre les clients. ProjectResource:128 → ActionService:263 → ProjectService forme le cycle de packages déjà identifié dans l’ADR 001. Pas d’abstraction spéculative à retirer ni de découpage Gradle dans cette story.
- Aucune API produit antérieure sur master. IfMatch.java:8–17 accepte 1 et "1", refuse +1 et les guillemets internes. Après V1.3.0, les clés historiques sans acteur restent réservées, rejeu 404 (ProjectResourceTest:95–105). Pas de montée de version sur une base 1.2 peuplée en 014. Comparer les noms et contenus complets sur copies, car generate-api.mjs:42 et git diff seuls peuvent manquer un fichier obsolète ou non suivi. Pas de dérive observée.

## Contrôles sur la révision locale

Journaux dans build/validation, commandes depuis la racine. Codes des reçus rapprochés des rapports. Aucune répétition des suites dans cet audit.

| Outil et périmètre | Commande ou méthode, sortie | Erreurs / avertissements et résultat |
| --- | --- | --- |
| Java 21, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all` 0 | 0 / 0 projet. build014.log, 73 s, 12 tâches exécutées sur 18, compileJava, compileTestJava et packaging couverts. 13 XML dans build/test-results/test, 98 passés sans erreur, échec ni omission. build014final.log 9 s, code 0, 17 à jour et une exécutée, sans répétition des tests |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | 0 / 0 dans build/reports/checkstyle/{main,test}.xml, 39 fichiers et 18 tests |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd --prefix web run check et run lint, 0 chacun | 0 / 0 projet, seuil ESLint zéro, sdk014/check.log et lint.log. Client généré hors ESLint |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd --prefix web test et run build, 0 après EPERM | 0 / 0 projet. sdk014/test.log, 58 sur huit fichiers en 6,43 s, build.log |
| Python, version non relevée | python -B -m unittest discover -s DOSSIER, quatre codes 0 en 012 | 0 / inconnus, python012-1 à 4.log sur fichiers inchangés, 3 + 12 + 4 + 4 tests dans tools, .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts |
| OpenAPI Generator 7.28.0 et HTTP | Comparaison api010/finalA et finalB en 012, sonde Node 0. proof43014/http.log sur paquet 013 identique côté serveur, sortie du processus non mesurée ici | 34 fichiers identiques, SDK cassé TS2724 code 2 puis 0 restauré. 35 vérifications HTTP réussies sur PostgreSQL jetable, quatre mutations sans condition 428 puis 200 ou 204 avec ETag. Diagnostics IDE B10 |
| Playwright 1.66.1, Chromium | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, code 0, mission ui14 unique | 0 / 0 projet. ui014.log, iac-ui-3937e23d6a4f/results.json, html/index.html, 31 traces. 31 succès en 26,155 s sans omission ni instabilité. Conteneurs, images et réseau retirés |
| IntelliJ Project Default | Inspect Code et get_file_problems errorsOnly=false, code interactif inconnu | Échec. Tableau d’inspection ci-dessus, état final incomplet |

Le partage de classes limité après extension du chemin bootstrap relève de la JVM. Le flux de progression Docker préfixé par PowerShell n’indique pas un échec du script. Dépréciation quarkusDev du plugin Quarkus 3.40.2 déjà identifiée en 013, absente du build 014.

## Exigences non fonctionnelles

| Risque et objectif | Protocole, résultat et limites |
| --- | --- |
| Lecture bornée et supervision | ActionResourceTest:504–543, statistiques Hibernate sur 1, 10 et 100 liens avec et sans inclusion, deux requêtes préparées, une sur 404. Assertions réussies. Listes et DOM estimés en O(projets + actions). Pas de budget p95 convenu, ni test de charge |
| Disponibilité et intégrité | PostgreSQL 17.12 jetable, quatre migrations, rollback et réinsertion vérifiés. key013 sur deux bases pour le mapping inchangé. Pas de nouvelle restauration de volume ni redémarrage persistant en 014 |
| Confidentialité | Identité locale fixe, refus testés avant rejeu. Noms et titres dans le journal. Boucle hôte via LocalBindingTest et mesure Windows de 012, réseau interne Docker pour les E2E. Pas de nouvel audit réseau de dépendances |
| Maintenabilité et portabilité | Java et web réussis sur le poste, analyses IDE incomplètes, aucun clone propre attesté. CI distante non sollicitée |
| Accessibilité et compatibilité | Chromium seul, six pièces axe décodées depuis results.json, zéro violation et zéro contrôle incomplet. Limites manuelles ci-dessous |

## Navigation et accessibilité

Chromium dans la pile isolée, iac-ui-3937e23d6a4f/artifacts sous build/validation. Vérification des preuves d’exécution réelles et des traces. Les deux revues ne constatent aucun obstacle sur les parcours exécutés.

| Écran, état, saisie | Étapes et résultat attendu | Observation et preuve |
| --- | --- | --- |
| Détail 1280 × 720, pointeur | Deux projets, deux actions, éditer, lier, recharger | Vérifié. UUID et états persistants, sélection refaite manuellement, 5 POST et 1 PATCH, workflow.test.ts:95, trace 13975 |
| Brouillon 390 × 844, pointeur | Refuser puis accepter le changement A vers B | Vérifié. Conservation puis abandon, données isolées après recharge, 4 POST et aucun PATCH, workflow.test.ts:37, trace e6af5 |
| Création au clavier | Créer, recharger, sélectionner | Vérifié. Projet réel et aria-current, ui.test.ts:126–151. Focus juste après création non établi |
| Lien 320 × 800, clavier | Tab, Entrée, Maj+Tab, flèche bas, annuler, rouvrir, subir un 403 puis réessayer | Vérifié. Retour au déclencheur puis focus sur alerte, sélection conservée. Après 204, Create New Action puis Tab vers Action Title. Contour et position visibles aux étapes contrôlées. Liste et refus simulés, liaison réelle. ui.test.ts:464–533 et ui-link-an-action-at-320px-with-the-keyboard-chromium/trace.zip |
| Perte de réponse et conflit | Couper le retour du 204, rejouer. Provoquer une modification concurrente | Vérifié. Confirmation seulement après rejeu, révision unique et décision explicite après conflit, ui.test.ts:58,535,664 |
| Liste et identifiants longs | Largeurs 320, 390, 768 et 1440, texte CSS 100 et 200 % | Vérifié sans débordement horizontal, results.json:1088–1146. Listes vides simulées. Axe sur liste vide 320 et 1440, détail réel, panneau de liaison, refus et succès |
| Édition de projet, nom long valide | Modifier seulement la description d’un projet nommé avec 128 fois U+1F680 | P1, échec de la condition statique et absence de parcours Chromium. 256 unités UTF-16 dépassent 255. Voir M39 pour la reproduction à réaliser |

Reste manuel le lecteur d’écran, le zoom natif, Échap dans les confirmations, le tactile, le double clic, la liaison entière au pointeur à 390 px et le masquage du focus. Un clic ou focus programmatique ne démontre pas la navigation depuis le chargement. Historique par panneau non prévu. Aucune certification WCAG.

## Risques à suivre hors critères figés

- En 013 déjà, la perte d’une réponse PATCH d’action exposait à un faux conflit. ActionForm.tsx:116–120 génère une clé neuve. ActionService:109–118 contrôle alors la révision déjà avancée et peut renvoyer 412. Aucun doublon avec une même clé, écrasement ou succès anticipé démontré. Cas distinct du 204 de 053. Tester la coupure du 200 après validation, contrôler la clé à UUID, révision et corps identiques, puis la renouveler après changement, une révision et un seul UPDATE. L’attribution du conflit à un autre utilisateur serait trompeuse. À considérer pour le backlog.
- Un GET 403 après un PATCH projet 412 laisserait les anciennes valeurs visibles. Le PATCH contrôle déjà lecture, modification et propriétaire (ProjectService:45–54,83–90). Pas de changement dynamique de droits dans le contexte local fixe. Tester 412 → refus → 503 si la politique évolue.
- Confirmer l’intention du produit sur le choix d’une liaison puis Save Action, qui peut abandonner la cible (ActionForm.tsx:70,116–120,239). Les deux Cancel, la présentation du projet principal depuis un projet lié et la restitution après recharge de liste en panne restent des sujets ergonomiques. Aucun échec des scénarios imposés de liaison observé.
- Suivre attentes de verrou, saturation du pool, p95, mémoire du navigateur, refus, 412, erreurs et rejeux sans clés ni contenus. Restreindre l’accès au journal et surveiller la limite de SERIAL à 2 147 483 647. Mesurer les listes à 100 et 10 000 actions et deux rejeux concurrents avant d’engager une pagination.

## Avis indépendants et reçus

[Registre](missions.json), [missions du cycle](../../cycles/014/missions.json). Validation par python tools/workflow.py --missions avant chaque délégation et avant verdict. Objectifs, critères, observations et limites par domaine ci-dessus. Relecteurs en contextes neufs sans historique, lots de deux, reprise des deux contextes UI pour les traces. Sessions pseudonymes v14 suivies du profil sans préfixe qa_. Modèle, coût et durées exactes non fournis. Créneaux locaux approximatifs, maximum trois minutes par mission d’audit. Outils de lecture PowerShell, Git, consultation des sources et rapports. Aucun fichier produit confié aux relecteurs.

- 20 h 02–04, perimetre et metier cartographient les changements et les six critères. 20 h 03–08, navigation et accessibilite préparent les parcours, architecture et regression recoupent les risques de rejeu, robustesse et securite examinent les invariants et performance estime les volumes.
- 20 h 08–09, couverture confirme le défaut d’édition relevé par robustesse. Statique et nonfunctional défavorables sur les diagnostics IDE. L’exécution a été coordonnée par le parent avec qa_execution, dont ui14. Aucune réexécution par l’audit. 20 h 09–11, navigation4 et accessibilite4 confirment les scénarios couverts. Vague 5 sans objet.
- 20 h 10–12, trace confirme M39 et les récurrences depuis 012 et 013, notamment persistance, environnement et génération. Le contrôle TypeScript historique de 044 est levé, le service JS incomplet relève de 043. Preuves SQL 011 et Python 012 historiques. Les XML Java ont été recomptés par le coordinateur.
- governance ne relève aucun dépassement établi. Séparation des rôles pour http58, sdk et mapping. Première tentative sur deux déclarée dans le cycle. Réserve sur l’absence de début et durée individuels de 046 et 058. Horodatages des pièces locales, http014/before.log à mcp-summary.json de 19 h 20 min 52 à 19 h 21 min 29, sql014/run.ps1 à comparison.json de 19 h 30 min 31 à 19 h 44 min 11. Ces plages ne certifient pas le plafond individuel de quinze minutes. Les registres sont déclaratifs. Accès aux registres externes et téléchargement Gradle visibles dans ui014.log, aucun coût disponible.
- Vers 20 h 12, synthese recommande NO GO au seuil qualité et pour M39, majeur sur C1. Le coordinateur confirme sur les XML de tests et d’inspection, la condition de validité React et la preuve d’acceptation serveur. Les inspections requièrent un accès interactif. Le travail restant ne dépend pas entièrement de cette intervention.

## Conversion des fiches

| Constat | Tâche | Décision | Prérequis | Responsable et revue |
| --- | --- | --- | --- | --- |
| B10 | 043 | Réemploi | 040 terminée | fix_contrat et qa_regression |
| B13 | 046 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| B14 | 047 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B15 | 048 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B19 | 057 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| M37 | 061 | Réemploi | Aucun | fix_backend et qa_robustesse |
| M39 | 063 | Création | Aucun | fix_interface et qa_navigation |

Les six autres tâches ouvertes restent rattachées à leurs constats historiques. M29/051 et M30/052 attendent les diagnostics Java, SDK et HTTP, M31/053 la sélection des environnements, M33/055 les usages des tests, M35/059 et M36/060 les usages Java. Les signatures des prompts décrivent parfois l’état de départ. Pour 051, la méthode actuelle est IfMatch.parseRevision(String) avec retour long. Pour 061, AuditLog.id est déjà Integer. Préserver les correctifs et les 24 exemples. L’exemple 043 illustre le projet et les réponses 428, 200 et 409. proof43014 couvre aussi les autres mutations. Aucune nouvelle API dans M39.

Vers 20 h 13–14, planification a rédigé uniquement le [prompt 063](../../story/task-063.md), après contrôle initial de code 0 signalant M39 sans attribution. Six réemplois, une création, aucune résolution par conversion. Le fichier web/tests/project-editor.test.tsx est à créer lors d’une réalisation autorisée. Les contrôles proposés dans le prompt restent à exécuter. Pas de nouvel exemple ni de changement des prompts existants.

`python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-200215-a9341fc/index.md --strict` renvoie 0. Ordre des fiches puis tâches historiques hors tableau, 043, 046, 047, 048, 057, 061, 063, 051, 052, 053, 055, 059, 060. Numéro suivant 064.

`python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` renvoie 0. Ordre global disponible, 043, 046, 047, 048, 051, 052, 057, 059, 060, 061, 063, 053, 055. Première tâche du plan, [043](../../story/task-043.md), en attente d’inspection. Première action indépendante du blocage IDE, caractériser [063](../../story/task-063.md). Reprise uniquement sur mandat, `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/20261221-200215-a9341fc/M39.md`.

Contrôle final, HEAD et index Git inchangés, application inverse à blanc du patch réussie. Seules écritures de cette mission, les neuf fichiers de cette édition et le prompt 063. Aucun changement de branche, correction, boucle, commit, publication ou nettoyage.

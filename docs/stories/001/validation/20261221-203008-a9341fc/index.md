# Story 001 - Audit UI du cycle 015 - NO GO

21 décembre 2026 à 20 h 30, reprise à 22 h 05. F:/work/Current/dev/iacockpit, story/001-projets-actions. Base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 et correctif local. [Story](../../story.md), [seuils](../../cycles/015/qualite.md), [suivi](../../cycles/015/suivi.md), [édition précédente](../20261221-200215-a9341fc/index.md).

Le seuil de zéro erreur et zéro avertissement brut, faibles inclus, échoue. Le témoin JPA reste en erreur et le dernier export global précède les changements. Les tests fonctionnels passent. M39 est résolu fonctionnellement, [063](../../cycles/015/task-063.md) reste ouverte uniquement pour l’export projet. La définition d’un nom blanc mérite une caractérisation séparée en M40. Le risque n’a pas été reproduit en navigateur et ne fonde pas le verdict.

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
| [M40](M40.md) | P2 | à confirmer | fix_interface | Aucune | Caractériser U+00A0 seul à la création et à l’édition |

## Révision contrôlée

Branche, HEAD, merge-base master HEAD, status --short --untracked-files=all, diff --cached, diff local et diff 494158b. De master à HEAD, 528 fichiers dont 71 ajouts web, 34 générés et quatre références Playwright. Comparaison brute au travail local, 549 fichiers suivis. Seul .idea/db-forest-config.xml est indexé. Profil Project_Default.xml modifié extérieurement et préservé. Hors périmètre, changements documentaires locaux du plan, des autres stories, spécifications, ADR et guide workflow.

Correctif build/validation/correctifs001-015.patch, 27 fichiers, SHA-256 832e2d63ff39636fb12cb234f68ce468629c48875e39b6076c7a26f410ce05ec. Comparaison binaire attestée dans le suivi. Conserver les 18 modifications locales src/web et les sept fichiers non suivis, IfMatch.java, LocalBindingTest, ActionServiceTest, AuditLogTest, generation.test.mjs, generated-client-contract.test.ts et project-editor.test.tsx. Les huit suppressions documentaires sous 001/story ont un pendant terminé. Aucun renommage 015. Les trois fichiers du delta 015 (ProjectEditor.tsx, project-editor.test.tsx, workflow.test.ts) utilisent l’anglais pour le code et les tests. Limites linguistiques historiques du rapport 014 inchangées.

## Inspection et rapprochement

IntelliJ Project Default, plugins 263.9005.84, indexation achevée à 18 h 54. Export projet complet avec tests de 19 h 14 min 50 à 19 h 17 min 10 dans build/validation/ide012/export-final. Les 21 empreintes XML concordent avec ide014/summary.json. Profil local a8c3a0f7 distinct du versionné e52b2c3d, différence customHeadersEnabled déjà signalée en 040. Comparer à profil identique avant décision.

| Photographie | Erreurs | Avertissements | Faibles | Portée et limites |
| --- | --- | --- | --- | --- |
| scopeXML | 1 | 420 | 3 | 157 chemins, dont 91 avec XML. 333 TYPO et 14 GRAMMAR_ERROR séparés |
| ide014/comparison.json | 1 | 438 | 3 | Périmètre élargi, 264 variables, 33 symboles JS, 55 Java principal et 86 Java test |
| Après export, avant 015 | 1 à la volée | inconnu | inconnu | Changement de .idea/sqldialects.xml et de l’exemple 002, ajout de generated-client-contract.test.ts après export. Le chemin non terminé de 050 était déjà absent et son successeur concorde |

Le suivi de 047 précise que le comparateur usage014/verify.py prend 012 comme référence (79 avertissements, dont 67 absents sur copie). Sur 014, 86 dont 74 absents et douze communs. Les 18 avertissements du delta 059, 060 et 061 (6, 2 et 10) sont inclus, sans double comptage. Le contrôle des usages JS par TypeScript passe de 33 à zéro avec les onze nouveaux tests. Il faut encore mesurer JSUnusedGlobalSymbols. Sur copies, env014 confirme la sensibilité à baseUrl (264 puis zéro, 49 au retrait puis zéro) et sql014 détecte les symboles SQL fictifs. La sélection des environnements ne doit pas écraser le workspace. Vérifier dans Persistence la source de l’unité JPA de IdempotencyKey avant le prochain export global indexé. Le connecteur ne donne pas accès à cette association.

En 015, ide015.json et ide015retry.json couvrent les trois fichiers modifiés, zéro diagnostic après reprise des deux délais dépassés. IdempotencyKey.java:16 conserve une erreur « Cannot resolve column 'actor_id' » à la volée, encore signalée après redémarrage. Total courant inconnu. B11, B12, B20 et M38 conservent leurs preuves de 014 sur contenu inchangé, dont la correction autorisée de l’exemple terminé 002. Aucun profil modifié par l’audit.

## Matrice métier

| Critère et scénario | Attendu et observé | Preuve |
| --- | --- | --- |
| C1 saisir et modifier | Deux projets distincts, actions retrouvées après resélection | workflow.test.ts:137-214, ProjectDetail.tsx:85–125 |
| C2 identité et planification | UUID et état visibles après recharge, état distinct de la planification | workflow.test.ts:156-214, ActionResourceTest:882 et ActionServiceTest:43–71 |
| C3 relier depuis A vers B | Même action visible une fois, rattachement principal conservé | workflow.test.ts:216-233, ActionResourceTest:526–535 |
| C4 autoriser et tracer | Huit couples permis, six commandes rejouées par un tiers refusées avant mutation, sans données, Location ni ETag. Acteur, date, objet et changements journalisés dans la transaction | DefaultGatewayTest:46–132, DenyAllAuthorizationService:15–23, AuditService:17–22, ActionResourceTest:483,618,679 et AuditLogTest:25–58 |
| C5 rejouer et protéger la version | Après perte du 204, même clé et révision, un seul incrément. 409 sur contenu divergent, 428 sans précondition, 412 périmé sans écrasement. Sur révision 12, entrée mal formée refusée 400 puis 13 après succès | ui.test.ts:535–591, ProjectResourceTest:110–122,328, ActionResourceTest:287–321,575–593, proof43014/http.log. Un lien et un audit comptés en sql011.txt:2, aucun nouveau comptage SQL en 014 |
| C6 attendre confirmation | Brouillon conservé, pas de succès après perte, confirmation et focus après rejeu | action-form.test.tsx:72,175,206 et ui.test.ts:535,809 |

## Conception et compatibilité

- Responsabilité, simplicité et duplication. La lecture de conflit du projet dans ProjectEditor.tsx:48–55 ne passe pas par la purge de ProjectDetail.tsx:23–30. La conservation des clés diffère entre création, liaison et édition dans ActionForm.tsx:116–155. Deux points précis à tester avant toute mutualisation.
- Extension et substitution. ActionState.java:10–14 et ProjectStatus.java:9–14 imposent les transitions également proposées à l’écran. Garder la parité lors des évolutions. Les doublures de conflict.test.tsx:31–89 couvrent le 412 avec et sans corps.
- Interfaces et dépendances. ProjectDetail.tsx:8–11 et ActionForm.tsx:14–22 bornent les échanges, api.ts:1–10 concentre les clients. ProjectResource:128 → ActionService:263 → ProjectService forme le cycle de packages déjà identifié dans l’ADR 001. Pas d’abstraction spéculative à retirer ni de découpage Gradle dans cette story.
- Aucune API produit antérieure sur master. IfMatch.java:8–17 accepte 1 et "1", refuse +1 et les guillemets internes. Après V1.3.0, les clés historiques sans acteur restent réservées, rejeu 404 (ProjectResourceTest:95–105). Pas de montée de version sur une base 1.2 peuplée en 014. Comparer les noms et contenus complets sur copies, car generate-api.mjs:42 et git diff seuls peuvent manquer un fichier obsolète ou non suivi. Pas de dérive observée.

La revue d’architecture signale une divergence entre javaWhitespace, le schéma \S et trim() pour U+00A0. Le prédicat du PATCH et la garde React divergent de manière vérifiable, mais l’acceptation effective à la création et le comportement complet sur données persistées ne sont pas établis. Retenir M40 P2 à confirmer. La correction de longueur M39 ne touche pas cette condition. Pour le principe de substitution, SecurityGateway.java:15-23 ne dépend que du prédicat AuthorizationService.java:6. Une seule implémentation en production. L’état local de ProjectEditor distingue brouillon, rejeu identique et échec 412. Aucune simplification requise. L’audit de la description enregistre la nature du changement sans le contenu libre (ProjectService.java:103). Le détail attendu reste à confirmer avant d’en conserver davantage.

## Contrôles sur la révision locale

Journaux dans build/validation, commandes depuis la racine. Codes des reçus rapprochés des rapports. Aucune répétition des suites dans cet audit.

| Outil et périmètre | Commande ou méthode, sortie | Erreurs / avertissements et résultat |
| --- | --- | --- |
| Java 21, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all` 0 | 0 / 0 projet. build014.log, 73 s, 12 tâches exécutées sur 18, compileJava, compileTestJava et packaging couverts. 13 XML dans build/test-results/test, 98 passés sans erreur, échec ni omission. build014final.log 9 s, code 0, 17 à jour et une exécutée, sans répétition des tests |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | 0 / 0 dans build/reports/checkstyle/{main,test}.xml, 39 fichiers et 18 tests |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd --prefix web run check et run lint, 0 chacun | 0 / 0 projet, seuil ESLint zéro, editor015-check.log et editor015-lint.log. Client généré hors ESLint |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd --prefix web test et run build, 0 chacun | 0 / 0 projet. editor015-test.log, 61 sur neuf fichiers en 9,93 s, editor015-build.log |
| Python, version non relevée | python -B -m unittest discover -s DOSSIER, quatre codes 0 en 012 | 0 / inconnus, python012-1 à 4.log sur fichiers inchangés, 3 + 12 + 4 + 4 tests dans tools, .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts |
| OpenAPI Generator 7.28.0 et HTTP | Comparaison api010/finalA et finalB en 012, sonde Node 0. proof43014/http.log sur paquet 013 identique côté serveur, sortie du processus non mesurée ici | 34 fichiers identiques, SDK cassé TS2724 code 2 puis 0 restauré. 35 vérifications HTTP réussies sur PostgreSQL jetable, quatre mutations sans condition 428 puis 200 ou 204 avec ETag. Diagnostics IDE B10 |
| Playwright 1.66.1, Chromium | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, codes 1 puis 0, missions red et green, une fois par état | 0 / 0 projet. ui015green.log, iac-ui-c4fcfc2f06ab/results.json, html/index.html, 32 traces. 32 succès en 37,587 s sans omission ni instabilité. Conteneurs, images et réseau retirés |
| IntelliJ Project Default | Inspect Code et get_file_problems errorsOnly=false, code interactif inconnu | Échec. Tableau d’inspection ci-dessus, état final incomplet |

Le partage de classes limité après extension du chemin bootstrap relève de la JVM. Le flux de progression Docker préfixé par PowerShell n’indique pas un échec du script. Dépréciation quarkusDev du plugin Quarkus 3.40.2 déjà identifiée en 013, absente du build 014.

Preuves [avant](../../cycles/015/avant-063.md) et [après](../../cycles/015/task-063.md). npm.cmd --prefix web test -- tests/project-editor.test.tsx, EPERM initial puis code 1, trois échecs et avertissement React act. Version finale code 0, 3/3, editor015-focused.log. ui015red.log, 31/32, bouton Save Project désactivé sur le nom valide, rapport iac-ui-a3ac873f623e. Aucune répétition à la reprise. Le build Gradle de 014 couvre le serveur inchangé. Le paquet web de ce build précède 063. Le build web et la pile Docker de 015 couvrent le nouveau client.

## Exigences non fonctionnelles

| Risque et objectif | Protocole, résultat et limites |
| --- | --- |
| Lecture bornée et supervision | ActionResourceTest:504–543, statistiques Hibernate sur 1, 10 et 100 liens avec et sans inclusion, deux requêtes préparées, une sur 404. Assertions réussies. Listes et DOM estimés en O(projets + actions). Pas de budget p95 convenu, ni test de charge |
| Disponibilité et intégrité | PostgreSQL 17.12 jetable, quatre migrations, rollback et réinsertion vérifiés. key013 sur deux bases pour le mapping inchangé. Pas de nouvelle restauration de volume ni redémarrage persistant en 014 |
| Confidentialité | Identité locale fixe, refus testés avant rejeu. Noms et titres dans le journal. Boucle hôte via LocalBindingTest et mesure Windows de 012, réseau interne Docker pour les E2E. Pas de nouvel audit réseau de dépendances |
| Maintenabilité et portabilité | Java et web réussis sur le poste, analyses IDE incomplètes, aucun clone propre attesté. CI distante non sollicitée |
| Accessibilité et compatibilité | Chromium seul, six pièces axe décodées depuis results.json, zéro violation et zéro contrôle incomplet. Limites manuelles ci-dessous |

## Navigation et accessibilité

Chromium dans la pile isolée, iac-ui-c4fcfc2f06ab/artifacts sous build/validation. Vérification des preuves d’exécution réelles et des traces. Les deux revues ne constatent aucun obstacle sur les parcours exécutés.

| Écran, état, saisie | Étapes et résultat attendu | Observation et preuve |
| --- | --- | --- |
| Détail 1280 × 720, pointeur | Deux projets, deux actions, éditer, lier, recharger | Vérifié. UUID et états persistants, sélection refaite manuellement, 5 POST et 1 PATCH, workflow.test.ts:137, trace 13975 |
| Brouillon 390 × 844, pointeur | Refuser puis accepter le changement A vers B | Vérifié. Conservation puis abandon, données isolées après recharge, 4 POST et aucun PATCH, workflow.test.ts:79, trace e6af5 |
| Création au clavier | Créer, recharger, sélectionner | Vérifié. Projet réel et aria-current, ui.test.ts:126–151. Focus juste après création non établi |
| Lien 320 × 800, clavier | Tab, Entrée, Maj+Tab, flèche bas, annuler, rouvrir, subir un 403 puis réessayer | Vérifié. Retour au déclencheur puis focus sur alerte, sélection conservée. Après 204, Create New Action puis Tab vers Action Title. Contour et position visibles aux étapes contrôlées. Liste et refus simulés, liaison réelle. ui.test.ts:464–533 et ui-link-an-action-at-320px-with-the-keyboard-chromium/trace.zip |
| Perte de réponse et conflit | Couper le retour du 204, rejouer. Provoquer une modification concurrente | Vérifié. Confirmation seulement après rejeu, révision unique et décision explicite après conflit, ui.test.ts:58,535,664 |
| Liste et identifiants longs | Largeurs 320, 390, 768 et 1440, texte CSS 100 et 200 % | Vérifié sans débordement horizontal, results.json:1088–1146. Listes vides simulées. Axe sur liste vide 320 et 1440, détail réel, panneau de liaison, refus et succès |
| Édition de projet 1280 × 720, pointeur et clavier | Créer avec 128 fois U+1F680, enregistrer une description seule, recharger et resélectionner, saisir 255 puis 256 points de code, revenir à 255 | Vérifié. UUID et nom conservés à la recharge. Deux PATCH 200, description puis nom, révisions initiales 0 puis 1. Aucune mutation à 256. workflow.test.ts:36-76, trace b93db, project-editor.test.tsx:37-93 |
| Nom U+00A0 seul | Créer puis modifier la description sans renommer | Non vérifié, P2 à confirmer, voir M40 |

Reste manuel le lecteur d’écran, le zoom natif, Échap dans les confirmations, le tactile, le double clic, la liaison entière au pointeur à 390 px et le masquage du focus. Un clic ou focus programmatique ne démontre pas la navigation depuis le chargement. Historique par panneau non prévu. Aucune certification WCAG.

## Risques à suivre hors critères figés

- En 013 déjà, la perte d’une réponse PATCH d’action exposait à un faux conflit. ActionForm.tsx:116–120 génère une clé neuve. ActionService:109–118 contrôle alors la révision déjà avancée et peut renvoyer 412. Aucun doublon avec une même clé, écrasement ou succès anticipé démontré. Cas distinct du 204 de 053. Tester la coupure du 200 après validation, contrôler la clé à UUID, révision et corps identiques, puis la renouveler après changement, une révision et un seul UPDATE. L’attribution du conflit à un autre utilisateur serait trompeuse. À considérer pour le backlog.
- Un GET 403 après un PATCH projet 412 laisserait les anciennes valeurs visibles. Le PATCH contrôle déjà lecture, modification et propriétaire (ProjectService:45–54,83–90). Pas de changement dynamique de droits dans le contexte local fixe. Tester 412 → refus → 503 si la politique évolue.
- Confirmer l’intention du produit sur le choix d’une liaison puis Save Action, qui peut abandonner la cible (ActionForm.tsx:70,116–120,239). Les deux Cancel, la présentation du projet principal depuis un projet lié et la restitution après recharge de liste en panne restent des sujets ergonomiques. Aucun échec des scénarios imposés de liaison observé.
- Suivre attentes de verrou, saturation du pool, p95, mémoire du navigateur, refus, 412, erreurs et rejeux sans clés ni contenus. Restreindre l’accès au journal et surveiller la limite de SERIAL à 2 147 483 647. Mesurer les listes à 100 et 10 000 actions et deux rejeux concurrents avant d’engager une pagination.

Compléments de couverture exploratoires. Activer l’écoute avant le premier refus de changement A vers B (workflow.test.ts:101-110) pour prouver l’absence de requête dès le refus. Parcourir depuis le chargement à 320 px par Tab puis Entrée, avec erreur PATCH et reprise. Les press ciblés de workflow.test.ts:8-15 ne prouvent pas cet ordre. Ne pas réutiliser de données résiduelles pour le nom fixe de 128 caractères supplémentaires. Mesurer aussi la mémoire par frappe pour un collage massif, Array.from alloue en proportion de la longueur brute.

## Avis et registre de reprise

[Mandat](mandat.md), [registre](missions.json), [missions du cycle](../../cycles/015/missions.json). Les quatorze déclarations v15 sont conservées. Les avis non archivés de la première session interrompue ne sont pas comptés comme preuves. Le premier contrôle du registre de reprise a détecté une enveloppe JSON incorrecte. Les quatorze entrées et chemins vides ont été rétablis et contrôlés avant la première délégation. Contrôle python tools/workflow.py --missions avant chaque lot et avant décision. Missions de reprise r15 suivies du profil sans qa_, suffixe 4 pour la seconde passe UI. Contextes neufs sans historique, lots de deux au plus. Outils de lecture Git et PowerShell sur sources, journaux et rapports. Aucune écriture confiée aux relecteurs. Créneaux locaux approximatifs, quatre minutes maximum par mission de relecture, durée exacte, modèle et coût non disponibles.

- 22 h 06–07, perimetre et metier confirment les chemins et C1 à C6 sur les cas couverts. 22 h 07–10, navigation et accessibilite préparent scénarios, architecture et regression isolent la divergence sur les blancs. Robustesse et securite confirment le risque sur le PATCH. Performance distingue les mesures SQL des estimations navigateur. L’avis d’architecture est défavorable sur C1. L’absence de cas exécuté conduit le coordinateur à demander une caractérisation avant tout changement de contrat.
- 22 h 10–11, couverture recommande la création puis la modification sur U+00A0 et les compléments ci-dessus. L’exécution est celle de qa_execution sous mandat du parent, aucune relance. Vague 5 sans objet en audit.
- 22 h 11–12, statique et nonfunctional confirment l’échec du seuil et les limites de l’export. Les codes npm proviennent du reçu 063, les journaux seuls ne les affichent pas. Les revues navigation4 et accessibilite4 ont examiné les résultats et les traces, dont 1-trace.network pour b93db. Les six pièces axe (results.json:324,449,534,939,944,949) sont vierges. Contraste mesuré au moins à 4,5 sur les états testés. Pas de nouveau navigateur piloté après arrêt de la pile, ni de vérification Unicode à 390 px.
- 22 h 12–13, trace rapproche 013 et 014. Les six causes d’inspection restent ouvertes ou sans preuve de levée. L’identité du correctif est attestée par le suivi. L’export antérieur ne couvre pas le nouvel état. Governance ne constate aucun dépassement. Séparation editor et navigation, deux missions qa_execution avant et après correction. Les registres sont déclaratifs. Deuxième tentative sur deux selon qualite.md, décompte non vérifiable indépendamment, aucun coût disponible. Les deux registres ont été recontrôlés avant verdict. Le créneau de reprise exclut l’interruption et la première session dont le détail n’est pas récupérable.
- 22 h 13–14, synthese recommande NO GO au seuil brut, M39 corrigé fonctionnellement, M40 à confirmer. Le coordinateur confirme sur le témoin JPA, les rapports et les XML de tests. Après vérification de la source JPA dans Persistence, refaire une inspection indexée complète avec les mêmes règles et mesurer aussi les avertissements faibles. Le protocole M40 peut être préparé indépendamment.

## Conversion des fiches

| Constat | Tâche | Décision | Prérequis | Responsable et revue |
| --- | --- | --- | --- | --- |
| B10 | 043 | Réemploi | 040 terminée | fix_contrat et qa_regression |
| B13 | 046 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| B14 | 047 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B15 | 048 | Réemploi | 040 terminée | fix_backend et qa_statique |
| B19 | 057 | Réemploi | 040 terminée | fix_outillage et qa_statique |
| M37 | 061 | Réemploi | Aucun | fix_backend et qa_robustesse |
| M40 | 064 | Création | Aucun | fix_interface et qa_navigation |

Sept autres tâches restent liées à leurs constats historiques. M39/063 attend l’export après correction démontrée. M29/051 et M30/052 attendent les diagnostics Java, SDK et HTTP, M31/053 la sélection des environnements, M33/055 les usages des tests, M35/059 et M36/060 les usages Java. Les signatures des prompts décrivent parfois l’état de départ. Pour 051, la méthode actuelle est IfMatch.parseRevision(String) avec retour long. Pour 061, AuditLog.id est déjà Integer. Préserver les correctifs et les exemples. Aucun changement de contrat dans M40.

22 h 14–15, qa_planification a rédigé uniquement [064](../../story/task-064.md) après le contrôle initial de code 0. Six réemplois, une création, aucune résolution par conversion. Vérification des profils et dépendances, du périmètre et des entrées de 064. Les 24 exemples restent inchangés. Celui de 043 illustre les réponses 428, 200 et 409 avec ETag.

`python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-203008-a9341fc/index.md --strict` renvoie 0. Ordre des fiches puis historiques, 043, 046, 047, 048, 057, 061, 064, 051, 052, 053, 055, 059, 060, 063. Numéro suivant 065.

`python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` renvoie 0. Ordre disponible, 043, 046, 047, 048, 051, 052, 057, 059, 060, 061, 063, 053, 055, 064. Première tâche du plan [043](../../story/task-043.md), en attente d’inspection. La caractérisation 064 peut commencer indépendamment sur mandat ultérieur. Commande de reprise ciblée sur autorisation uniquement, `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/20261221-203008-a9341fc/M40.md`.

Branche, HEAD et index Git préservés. Seules écritures de reprise dans cette édition et le nouveau prompt 064. Aucun changement de produit, réexécution des suites, commit, publication, nettoyage ou nouveau cycle.
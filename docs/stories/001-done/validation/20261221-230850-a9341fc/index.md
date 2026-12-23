# Story 001 — Audit UI du cycle 016 — NO GO

Le 21 décembre 2026 à 23 h 08, F:/work/Current/dev/iacockpit, story/001-projets-actions. Base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec changements locaux. [Critères](../../story.md), [règles](../../cycles/016/qualite.md), [arbitrage](../../cycles/016/suivi.md), [audit 015](../20261221-203008-a9341fc/index.md).

L’intégration échoue au seuil de zéro diagnostic brut, avertissements faibles compris. Les contrôles fonctionnels passent. Les cinq fichiers web modifiés après l’export nécessitent une nouvelle inspection globale. Un travail local reste possible dès maintenant sur les documents générés de 043. Les interventions sur le projet IDE ouvert et sur les fichiers extérieurs à la story restent conditionnées à leurs responsables.

- Cause stable : ide.profile.coverage
- Cause stable : api.generated.inspections
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : ide.http.environment

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B10](B10.md) | P1 | à corriger | fix_contrat | Aucune | Produire la documentation du SDK avec liens et tableaux valides |
| [B14](B14.md) | P1 | contrôle bloqué | fix_backend | Aucune | Qualifier les usages des tests Java |
| [B15](B15.md) | P1 | contrôle bloqué | fix_backend | Aucune | Vérifier les usages Java applicatifs |
| [B19](B19.md) | P1 | contrôle bloqué | fix_outillage | Aucune | Résoudre les variables des exemples |
| [M37](M37.md) | P1 | contrôle bloqué | fix_backend | Aucune | Confirmer les diagnostics du journal |
| [M39](M39.md) | P1 | contrôle bloqué | fix_interface | Aucune | Confirmer la disparition du diagnostic de la doublure |
| [M40](M40.md) | P2 | contrôle bloqué | fix_interface | Aucune | Inspecter la version finale après la décision sur les blancs |

## État de travail et inspection

Git status --short --untracked-files=all, diff --cached, diff local et diff depuis merge-base master HEAD. Comparaison brute à la base, 549 fichiers suivis. Avant audit 329 entrées locales, seuls .idea/db-forest-config.xml et .idea/jpa.xml indexés. Profil Project_Default.xml modifié extérieurement et conservé. De master à HEAD, 131 ajouts dans src et web. Localement 20 changements suivis dans ces racines et 7 fichiers non suivis indispensables au lot, IfMatch.java, LocalBindingTest, ActionServiceTest, AuditLogTest, generated-client-contract.test.ts, generation.test.mjs et project-editor.test.tsx. Ne pas omettre IfMatch à la livraison (imports dans ActionResource:15 et ProjectResource:24). Sous build/validation, correctifs001-016.patch SHA-256 56F0E06016D7C42741D2C05E28EA59F0D36FAE4030EDE2D8B0E07363B2F50A6E. Les 29 empreintes Git finales concordent, y compris sqldialects.xml et l’exemple terminé 002 corrigé avec accord explicite en 014. Neuf suppressions documentaires avec homologues terminés. Hors attribution, plan, autres stories, spécifications, ADR, guide workflow et changements transversaux des compétences. Les ajouts 016 de code et tests sont en anglais. Conserver les limites historiques de 014 pour le reste.

IntelliJ Project Default à 22 h 43, plugins 263.9005.84, 48 XML dans ide016/export, summary.json, comparison.json, other.json et markdown.json. Profil actif a8c3a0f7 et versionné e52b2c3d distincts (customHeadersEnabled). Contrôler leur concordance et la fin d’indexation au prochain passage. Lecture de l’export avec avertissements, code interactif inconnu.

| Ensemble à l’export | Erreurs | Avertissements | Faibles |
| --- | --- | --- | --- |
| Comparaison 157 chemins, dont 119 avec XML | 0 | 406 | 0 |
| web/src/generated/docs | 0 | 140 | 0 |
| Cycles historiques, anciens liens | 0 | 24 | 0 |
| web/playwright-report | 1 | 3331 | 943 |
| Deux copies des compétences, dont talk-deck/templates/theme.css | 2 | 10 | 34 |
| openapitools.json à la racine | 0 | 4 | 0 |
| docs/workflow-dev.html | 0 | 0 | 3 |
| Projet entier | 3 | 3915 | 980 |

Le code et le SDK livré cumulent 546 avertissements, 570 avec les rapports de cycles. Diagnostics linguistiques séparés, 51 234 TYPO, 64 GRAMMAR_ERROR et 53 STYLE_SUGGESTION. Transmettre les alertes extérieures aux propriétaires sans réécrire rapports, historiques ni compétences. L’export 014 comportait 438 avertissements comparables. Les 33 alertes TypeScript du SDK ont disparu. Une alerte supplémentaire touche le test de 063. Restent 55 Java applicatifs, 86 Java de test et 264 variables HTTP identiques à 014 par emplacement, règle, sévérité et message. Les sous-ensembles 051 à 061 ne s’additionnent pas. Les données onTheFly de comparison.json sont historiques. targeted.json confirme les variables de 007 et 043 mais ne reproduit pas en direct les diagnostics d’AuditLog et ProjectResourceTest.

B13/046 résolu, [preuve](../../cycles/016/task-046.md), jpa-after-refresh.json et export sans erreur sur actor_id. B18/040 n’est pas rouvert. La preuve attendue sur les cinq fichiers modifiés après export relève des tâches 063 et 064. fixed.json ne contient aucun diagnostic à la volée sur ProjectList et ProjectEditor, components.test, project-editor.test et workflow.test. Le total global final reste inconnu.

## Matrice métier et risques

| Critère | Action, risque et résultat obtenu | Preuves sur la version auditée |
| --- | --- | --- |
| C1 saisir et modifier | Créer deux projets et leurs actions, modifier et retrouver après recharge. Blanc refusé localement, ancien projet repérable par UUID | workflow.test.ts:39-119,343-437 |
| C2 identité et planification | Même identifiant, état conservé, planification distincte | workflow.test.ts:343-437, ActionResourceTest:882 |
| C3 référence unique | Lier depuis A vers B, une référence conservant le projet principal | ActionService:204-225, workflow.test.ts:431-437 |
| C4 autoriser et tracer | Acteur contrôlé avant restitution, refus sans données ni en-têtes sensibles, événement lié à la transaction | DefaultGatewayTest:55-132, ReplayAssertions:16-56, AuditService:18-22, ActionResourceTest:679-713 |
| C5 rejouer et protéger | Même clé et révision au rejeu du 204, un incrément. Commandes concurrentes 204 et 412 avec audit unique, 409 si contenu divergent | ui.test.ts:535-590, ActionResourceTest:131-206,287-321 |
| C6 attendre confirmation | Après perte de réponse, erreur et saisie conservée puis succès confirmé au rejeu | ui.test.ts:535-590 et action-form.test.tsx:72,175,206 |

Limites hors critères figés. La couverture juge majeur le risque de faux conflit après perte d’un PATCH d’action 200. Comme en 015, ActionForm.tsx:119 crée une clé neuve alors que la révision a pu avancer. C5 concerne le rejeu à clé identique, C6 le succès après confirmation. Aucune violation de ces deux garanties démontrée. Prévoir au backlog un test de coupure après écriture avec même corps et révision, puis modification du brouillon, une seule mutation et aucune annonce de succès prématurée. Vérifier également l’expiration suivie d’un 403 sur données en cache et le rollback après insertion de l’audit. Tester une description sentinelle absente du journal sur CREATE et UPDATE projet.

## Contrôles sur a9341fc avec travail local

Commandes depuis la racine, journaux dans build/validation. Résultats de qa_execution et reçus [046](../../cycles/016/task-046.md), [063](../../cycles/016/task-063.md), [064](../../cycles/016/task-064.md). Aucun rejeu pendant l’audit.

| Outil et portée | Commande, code | Preuve et diagnostics |
| --- | --- | --- |
| Java 21.0.8, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all`, 0 | build016.log, 112 s, 10 tâches exécutées, 8 à jour dont compileJava et compileTestJava. 98 tests sur 13 suites. 0 erreur et 0 avertissement projet. Avis externe OpenJDK sur le partage de classes. Serveur inchangé, paquet antérieur aux cinq modifications UI |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | build/reports/checkstyle/main.xml et test.xml, 0 erreur et 0 avertissement |
| TypeScript 5.9.3 et ESLint 10.17.0 | `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`, 0 chacun | fix016-check.log et fix016-lint.log, 0 erreur et 0 avertissement, seuil ESLint 0, généré hors lint |
| Vitest 4.1.12 et Vite 7.3.8 | `npm.cmd --prefix web test` et `npm.cmd --prefix web run build`, 0 chacun | fix016-test.log et fix016-build.log, 71/71 sur 9 fichiers en 7,58 s et 95 modules, 0 erreur et 0 avertissement. Tests ciblés components et project-editor, EPERM au démarrage puis 0, 30 tests avant, 32 après |
| Python, version inconnue | `python -B -m unittest discover -s DOSSIER`, quatre codes 0 en 012 | python012-1 à 4.log, 23 tests inchangés, tools, scripts story-loop-fr et deux copies story-docs. Avertissements inconnus |
| OpenAPI Generator 7.28.0 | comparaison api010/finalA et finalB, sonde SDK TypeScript 2 puis 0 | [043](../../cycles/016/task-043.md), 34 fichiers identiques, retrait d’ActionDTOToJSON détecté TS2724 puis restauration. proof43014/http.log sur serveur identique, 35 assertions HTTP dont 428 sans condition puis 200 ou 204 avec ETag, sortie processus inconnue. B10 ouvert |
| Playwright 1.66.1, Chromium | `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, 1 puis 0 et 0 sur états distincts | ui016.log, ui016measure.log puis ui016final.log. Trois comparaisons de fractions de seconde en échec sur 36, puis 36/36 et 37/37 en 28,917 s sans omission ni instabilité. 0 erreur et 0 avertissement produit final. Réseau, images et conteneurs retirés |
| IntelliJ | Inspect Code et get_file_problems errorsOnly=false | Échec au seuil, tableau précédent, sortie interactive inconnue |

## Conception et compatibilité

- IfMatch.java:8-25 concentre le décodage. 1 et "1" acceptés, absence 428, valeur malformée 400. AuthorizationService:5-6 expose une décision substituable, GatewayTest:22,34. Pas d’abstraction supplémentaire justifiée. Le cycle de packages ProjectResource:34 → ActionService:35 → ProjectService est reporté par ADR 001.
- ProjectEditor.tsx:6-11 et ActionForm.tsx:41-43 reflètent les transitions de ProjectStatus et ActionState. Parité actuelle, à tester lors des extensions. La divergence entre trim et Java sur U+00A0 est désormais voulue. Amélioration facultative pour ProjectList.tsx:41,81, distinguer la limite de 255 points de code de l’unicité dans l’erreur de création.
- Aucune API antérieure dans master. V1.3 réserve les clés historiques sans acteur et renvoie 404, ProjectResourceTest:95-106. Une montée sur base 1.2 peuplée reste exploratoire. Les exemples du SDK contiennent des valeurs à substituer (ProjectResourceApi.md:148-167), ne pas les présenter comme exécutables tels quels.

## Exigences non fonctionnelles

| Famille | Protocole, mesure et décision |
| --- | --- |
| Volume et supervision | ActionResourceTest:504-543 sur 1, 10 et 100 liens, inclusion activée ou non, deux requêtes préparées, une sur 404. Assertions réussies. Listes non bornées, mémoire estimée linéaire. Pas de SLO p95 ni de charge imposée. Comparer à froid et après préchauffage 100 et 10 000 actions avant de paginer |
| Intégrité et reprise | PostgreSQL jetable, quatre migrations, audit et rollback vérifiés, AuditLogTest:25-58. Pas de nouvelle restauration de volume. Surveiller la capacité de SERIAL et l’attente de verrous |
| Confidentialité | Refus avant rejeu, LocalBindingTest et écoute hôte locale, réseau interne Docker pour la pile isolée. Limiter l’accès au journal. Aucun nouveau sondage distant des dépendances |
| Exploitabilité | Suivre latences p95, taux de refus et conflits, erreurs 5xx, saturation et mémoire. Corrélation limitée dans application.properties:27, éviter clés et contenu métier dans les mesures |
| Portabilité et maintenance | Build local réussi. Pas de preuve de clone propre ou CI distante. Seuil IDE obligatoire en échec |
| Accessibilité | Chromium sur données isolées, preuves et limites ci-dessous |

## Navigation et accessibilité

Chromium isolé, build/validation/iac-ui-3d733e77b016, results.json:1716-1719, html/index.html et 37 traces. Les parcours couverts sont vérifiés sans obstacle bloquant constaté.

| Écran, état et saisie | Étapes et observation conforme | Preuve |
| --- | --- | --- |
| Liste et détail 1280 × 720, pointeur | Créer deux projets et deux actions, modifier, lier et recharger, retrouver les identités après resélection | workflow.test.ts:343-437 |
| Création et édition 1280 × 720, clavier | Espace ASCII et U+00A0 refusés sans POST, erreur associée, ancien nom blanc remplacé à l’écran par UUID. Description conservée, un PATCH 200 après renommage, révision 0 à 1. Alpha et espace interne intacts. Limite de 255 points de code | workflow.test.ts:39-119,209, trace 0e75c |
| Brouillon 390 × 844, pointeur | Refuser puis accepter le passage à B, conserver puis abandonner la saisie. Actions isolées à la resélection | workflow.test.ts:284-340, trace e6af5 |
| Liaison 320 px, clavier | Retarder le refus puis perdre la réponse dans un autre scénario, vérifier absence de succès anticipé, confirmer après rejeu et contrôler le focus | ui.test.ts:535-590,809-843 |
| Liste vide simulée, détail réel et panneau de liaison | De 320 à 1440 px, texte CSS jusqu’à 200 %, pas de débordement constaté. Six pièces axe sur deux listes vides, détail, panneau, refus et succès | results.json, empty-axe à linked-axe |

Aucune nouvelle session interactive après retrait de la pile. Vérifications manuelles restantes, lecteur d’écran, zoom natif, focus non masqué et séquence depuis le chargement, Échap, tactile, liaison au pointeur à 390 px, double clic et noms blancs sur mobile. Restauration automatique de sélection non vérifiée. Aucune certification WCAG.

À 320 × 800, Tab et Entrée jusqu’à Edit Review puis au panneau, Cancel restitue le focus au déclencheur, refus vers l’alerte, succès vers Create New Action (ui.test.ts:474-589). Six pièces axe sans violation ni résultat incomplet (results.json:322-324,447-449,532-534,937-949), contraste Edit Project au moins 4,5 pour 1 (ui.test.ts:217).

## Registre et indépendance

[Mandat](mandat.md), [missions](missions.json), [registre 016](../../cycles/016/missions.json). Missions locales pseudonymes v1 et suivantes dans l’ordre du registre. Contextes neufs sans historique, lots de deux au plus. Contrôle python tools/workflow.py --missions avant chaque lancement et avant décision. Lecture PowerShell et Git des sources, rapports et journaux. Zéro écriture produit confiée. Durées locales approximatives, plafond trois minutes par mission de lecture. Modèle exact et coûts non exposés.

- 23 h 09–10, v1 et v2 ont établi la carte et les critères C1 à C6. v1 signale le risque de livraison incomplète sans les fichiers non suivis.
- 23 h 10–13, v3 et v4 préparent les parcours et limites UI. v5 et v6 confirment les réserves de conception et migration. v7 et v8 examinent concurrence et confidentialité. v9 distingue les coûts estimés des requêtes vérifiées.
- 23 h 13–14, v10 rapproche les critères des tests et soulève le risque du PATCH. Pas de tests ajoutés. Vague 4, qa_execution sous mandat parent sur chaque état, sans répétition. 23 h 14–16, v11 et v12 confirment l’échec du seuil et les preuves non fonctionnelles. Les valeurs à la volée 2/264/3 signalées par v11 sont historiques et ne remplacent pas fixed.json. Écarts linguistiques historiques signalés sur 0b1756e, 7a24c1b et 3ed8395, aucun historique réécrit. v13 et v14 reprennent les rôles UI sur les preuves finales. Vague 5 sans objet en audit.

- 23 h 16–17, v15 confirme les six critères dans les limites documentées. 014 et 015 se fondaient sur le même export. B13 levée, M39 et M40 corrigées fonctionnellement, profil global incomplet après les changements. Conserver B10 pour les documents livrés. Les 48 empreintes XML de summary.json et celle du profil actif concordent.
- v16 confirme les rôles distincts et une reprise ciblée. Écart documentaire mineur, [registre](../../cycles/016/missions.json) lignes 117–128, finalui16 déclaré avant measure16. Chronologie réelle des results.json le 21 décembre, heure de Paris, ui16 à 22 h 55 min 29 s (ef227157ffa1), measure16 à 23 h 00 min 05 s (3ab9484367c5), finalui16 à 23 h 06 min 58 s (3d733e77b016). Le reçu 064 respecte cet ordre. Première tentative sur deux selon qualite.md après déblocage, plafond non vérifiable indépendamment à partir du numéro. Ni dépassement avéré ni coût externe identifié. Les registres sont déclaratifs. Aucun cycle relancé.

- 23 h 17–18, v17 recommande NO GO au seuil brut. Décision confirmée par le coordinateur après contrôle des registres, des empreintes et des rapports. Les différences de currentHashes concernent les cinq fichiers web et l’ancien chemin 050 déjà absent lors de la comparaison précédente, dont le successeur terminé concorde. Vérifier également le paquet final après les modifications UI. Les preuves transmises aux relecteurs figurent dans [le dossier de travail](preuves.md).
- 23 h 18–19, v18 valide sept réemplois sans création ni modification des prompts. Pour 043 joindre impérativement [B10 de cette édition](B10.md) au mandat. Le prompt couvre web/src/generated mais ne détaille ni les contre-tests Markdown ni le build web. La fiche les complète.

## Conversion des fiches

| Constat | Tâche réemployée | Prérequis | Responsable et relecteur |
| --- | --- | --- | --- |
| B10 | 043 | 040 terminée | fix_contrat et qa_regression |
| B14 | 047 | 040 terminée | fix_backend et qa_statique |
| B15 | 048 | 040 terminée | fix_backend et qa_statique |
| B19 | 057 | 040 terminée | fix_outillage et qa_statique |
| M37 | 061 | Aucun | fix_backend et qa_robustesse |
| M39 | 063 | Aucun | fix_interface et qa_navigation |
| M40 | 064 | Aucun | fix_interface et qa_navigation |

Les six autres tâches ouvertes restent rattachées à leurs fiches historiques. Les diagnostics Java et HTTP conditionnent M29/051, la variable HTTP M30/052, dix alertes HTTP M31/053. Cinq avertissements Java affectent M33/055, six M35/059 et deux M36/060. Les références historiques à des signatures initiales ne doivent pas faire régresser IfMatch.parseRevision(String) de type long ou AuditLog.id de type Integer. Les 24 exemples restent inchangés. Celui de 043 illustre les réponses 428, 200 et 409 avec ETag et clé unique.

Première tâche disponible [043](../../story/task-043.md). Pour une reprise ultérieure autorisée, `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/20261221-230850-a9341fc/B10.md`. Travailler sur les entrées de génération et deux copies isolées. Les 13 variables HTTP de son exemple nécessitent en parallèle l’intervention de 057. Consolider ensuite les inspections sur un même état. Aucun renommage ni résolution par conversion.

Contrôle initial 0. `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-230850-a9341fc/index.md --strict` code 0, ordre 043, 047, 048, 057, 061, 063, 064, 051, 052, 053, 055, 059, 060. Numéro suivant 065.

`python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` code 0, ordre 043, 047, 048, 051, 052, 057, 059, 060, 061, 063, 053, 055, 064. Profils et prérequis compatibles. Git vérifié, branche et index conservés. Seules écritures dans cette édition, sans changement de produit, commit, publication, nettoyage ou nouveau cycle.

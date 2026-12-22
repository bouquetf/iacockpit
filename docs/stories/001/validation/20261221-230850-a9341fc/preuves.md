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

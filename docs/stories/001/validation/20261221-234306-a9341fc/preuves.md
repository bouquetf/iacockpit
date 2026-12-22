# Matrice transmise pour contrôle indépendant

Voir [mandat](mandat.md) et [cycle](../../cycles/017/suivi.md). Le build de référence est désormais build017.log. L’export de comparaison est ide017/export et les trois derniers contrôles ciblés se trouvent dans ide017/reselected.json.

## Inspection globale du 21 décembre à 23 h 47 min 26

IntelliJ Project Default sur a9341fc avec changements locaux. Sous build/validation/ide017, 46 fichiers dans export, summary.json, comparison.json, by-path.json et all-alerts.json. Sortie interactive inconnue. Profil actif a8c3a0f7 et versionné e52b2c3d distincts (customHeadersEnabled), conserver cette limite. Aucun réglage modifié pendant la revue.

| Ensemble à l’export | Erreurs | Avertissements | Faibles |
| --- | --- | --- | --- |
| comparison.json, 195 entrées, 104 avec XML | 0 | 150 | 0 |
| dont src/main et src/test | 0 | 55 et 86 | 0 |
| dont exemples HTTP de 001 | 0 | 9 | 0 |
| web/src, scripts et tests | 0 | 0 | 0 |
| Cycles historiques, anciens liens | 0 | 24 | 0 |
| web/playwright-report | 1 | 3331 | 943 |
| Deux copies des compétences | 2 | 10 | 34 |
| openapitools.json à la racine | 0 | 4 | 0 |
| docs/workflow-dev.html | 0 | 0 | 3 |
| Projet entier | 3 | 3519 | 980 |

Seuil zéro non atteint. Les 141 diagnostics Java persistent en lot (120 unused declaration, 20 unused et un SameReturnValue) malgré les 31 fichiers vierges à la volée dans java.json. En HTTP, httpcheck1.json à 251 après sélection de 043 est intermédiaire. Le lot et httpcheck2.json comptent neuf HttpClientUnresolvedVariable sur le seul exemple terminé 017 aux lignes 4, 7, 10, 13 et 16. Les 24 profils de test et 104 entrées fictives autorisés ne remplacent pas la sélection effective par le propriétaire. Aucun envoi HTTP ni modification des préférences par les agents. Après renommage sans changement de contenu des exemples 043 et 053, after-rename.json relève respectivement 13 et 10 alertes sur les nouveaux chemins et neuf sur 017. Le propriétaire a resélectionné les trois profils. reselected.json est vierge pour les trois, soit 24 exemples sans alerte à la volée avec les 21 inchangés. Aucun lot postérieur ne le confirme. Ne pas additionner ces résultats. SDK et fin d’indexation non confirmés indépendamment.

Le sous-ensemble scopeXML de summary.json compte séparément 157 chemins, dont 72 avec XML et 145 avertissements. En 016, comparison.json comptait 187 entrées dont 119 avec XML et 406 avertissements. Le tableau 016 mélangeait les 157 chemins de scopeXML et ces 119 entrées. Ne pas additionner ces sélections. Diagnostics linguistiques de l’ensemble du projet séparés, 53 261 TYPO, 64 GRAMMAR_ERROR et 53 STYLE_SUGGESTION. Transmettre les alertes extérieures aux propriétaires sans réécrire rapports, historiques ni compétences.

## Rapprochement des fiches

- B10/043 validée sur les diagnostics ciblés du SDK. [Reçu](../../cycles/017/task-043.md), 35 fichiers identiques, 127 liens et 187 lignes contrôlés. Liens, ancres, bordures et suppression d’une page avec son entrée détectés sur copie. Les 140 avertissements Markdown de 016 ont disparu. Le WARN bêta de l’outil relève du critère de 052.
- M31/053 validée. La liaison perd son 204 et reprend, sans doublon. Le test Java établit séparément l’unicité du journal (ActionResourceTest:165-206). Les profils après renommage sont suivis en 057.
- M39/063 et M40/064 validées. Le symbole inutilisé de la doublure a disparu. Le navigateur vérifie la limite en points de code et le refus des noms blancs. Les cinq fichiers modifiés après l’export 016 sont désormais couverts.
- B13/046 et B18/040 ne sont pas rouverts. Les 24 alertes historiques de liens restent hors attribution. Ne pas modifier les preuves antérieures.
- M30/052 confirmé. Sur build/validation/verify052/local.diff, la procédure du guide (docs/guides/gestion-projets-actions.md:261-268) donne 127.0.0.1 au lieu de localhost dans runtime.ts:15 et les guides ActionResourceApi et ProjectResourceApi:3. current.log confirme la conformité du JAR actuel. Conserver les serveurs explicites. Le WARN de support bêta 3.1 dans D-run-generate-api.log:6 est un avis du générateur et reste pertinent pour le seuil brut de 052.
  
## Matrice métier et risques

| Critère | Action, risque et résultat obtenu | Preuves sur la version auditée |
| --- | --- | --- |
| C1 saisir et modifier | Créer deux projets et leurs actions, modifier et retrouver après recharge. Blanc refusé localement, ancien projet repérable par UUID | workflow.test.ts:39-119,343-437 |
| C2 identité et planification | Même identifiant, état conservé, planification distincte | workflow.test.ts:343-437, ActionResourceTest:882 |
| C3 référence unique | Lier depuis A vers B, une référence conservant le projet principal | ActionService:204-225, workflow.test.ts:431-437 |
| C4 autoriser et tracer | Acteur contrôlé avant restitution, refus sans données ni en-têtes sensibles, événement lié à la transaction | DefaultGatewayTest:55-132, ReplayAssertions:16-56, AuditService:18-22, ActionResourceTest:679-713 |
| C5 rejouer et protéger | Même clé et révision au rejeu du 204, un incrément. Commandes concurrentes 204 et 412 avec audit unique, 409 si contenu divergent | ui.test.ts:535-590, ActionResourceTest:131-206,287-321 |
| C6 attendre confirmation | Après perte de réponse, erreur et saisie conservée puis succès confirmé au rejeu | ui.test.ts:535-590 et action-form.test.tsx:72,175,206 |

Limites hors critères figés. Deux relecteurs évaluent différemment (P2 à majeur) le risque de faux conflit après perte d’un PATCH d’action 200. Comme en 015, ActionForm.tsx:119 crée une clé neuve alors que la révision a pu avancer. C5 concerne le rejeu à clé identique, C6 le succès après confirmation. Aucune violation de ces deux garanties démontrée. Prévoir au backlog un test de coupure après écriture avec même corps et révision, puis modification du brouillon, une seule mutation et aucune annonce de succès prématurée. Vérifier également l’expiration suivie d’un 403 sur données en cache et le rollback après insertion de l’audit. Tester une description sentinelle absente du journal sur CREATE et UPDATE projet.

## Contrôles sur a9341fc avec travail local

Commandes depuis la racine, journaux dans build/validation. Résultats consolidés par qa_execution et [reçus du cycle 017](../../cycles/017/suivi.md). Aucun rejeu pendant l’audit.

| Outil et portée | Commande, code | Preuve et diagnostics |
| --- | --- | --- |
| Java 21.0.8, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all`, 0 | build017.log, 92 s, 10 tâches exécutées, 8 à jour dont compileJava et compileTestJava. 98 tests sur 13 suites. 0 erreur et 0 avertissement projet. Avis externe OpenJDK sur le partage de classes. Paquet 017 vérifié |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | build/reports/checkstyle/main.xml et test.xml, 0 erreur et 0 avertissement |
| TypeScript 5.9.3 et ESLint 10.17.0 | `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint`, 0 chacun | docs017retry/check.log et lint.log, 0 erreur et 0 avertissement, seuil ESLint 0, généré hors lint |
| Vitest 4.1.12 et Vite 7.3.8 | `npm.cmd --prefix web test` et `npm.cmd --prefix web run build`, 0 chacun | docs017retry/test-retry.log et build.log, Vitest 1 au lancement EPERM puis 0, 74/74 sur 9 fichiers en 5,65 s. 0 erreur et 0 avertissement final |
| Python, version inconnue | `python -B -m unittest discover -s DOSSIER`, quatre codes 0 en 012 | python012-1 à 4.log, 23 tests inchangés, tools, scripts story-loop-fr et deux copies story-docs. Avertissements inconnus |
| OpenAPI Generator 7.28.0 | Node 24.22.1, npm.cmd --prefix web run generate:api sur copies A et B et quatre commandes web, codes 0 | verify052/codes.log et D-run-generate-api.log:6. WARN bêta 3.1. Trois contrôles de génération A, B et D conformes aux 35 fichiers, C différente du SDK livré. Dérive volontaire de ProjectDTO détectée dans son modèle et son guide. Sonde TS2724 code 2 puis 0 après restauration. proof43014/http.log sur serveur identique, 35 assertions HTTP dont 428 sans condition puis 200 ou 204 avec ETag, sortie processus inconnue |
| Playwright 1.66.1, Chromium | `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, 0 | ui017.log, 37/37 en 31,416 s sans omission ni instabilité. 0 erreur et 0 avertissement produit. Réseau, images et conteneurs retirés |
| IntelliJ | Inspect Code et get_file_problems errorsOnly=false | Échec au seuil, tableau précédent, sortie interactive inconnue |

## Conception et compatibilité

- IfMatch.java:8-25 concentre le décodage. 1 et "1" acceptés, absence 428, valeur malformée 400. AuthorizationService:5-6 expose une décision substituable, GatewayTest:22,34. Pas d’abstraction supplémentaire justifiée. Le cycle de packages ProjectResource:34 → ActionService:35 → ProjectService est reporté par ADR 001.
- ActionService.java:117,212,238 et ProjectService.java:89 comparent une révision nullable malgré le contrat de IfMatch. Simplification facultative, passer une primitive et conserver la comparaison après rejeu. Aucun contournement du contrôle HTTP démontré.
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

Chromium isolé, build/validation/iac-ui-bf9749467b21, results.json html/index.html et 37 traces. Les parcours couverts sont vérifiés sans obstacle bloquant constaté.

| Écran, état et saisie | Étapes et observation conforme | Preuve |
| --- | --- | --- |
| Liste et détail 1280 × 720, pointeur | Créer deux projets et deux actions, modifier, lier et recharger, retrouver les identités après resélection | workflow.test.ts:343-437 |
| Création et édition 1280 × 720, clavier | Espace ASCII et U+00A0 refusés sans POST, erreur associée, ancien nom blanc remplacé à l’écran par UUID. Description conservée, un PATCH 200 après renommage, révision 0 à 1. Alpha et espace interne intacts. Limite de 255 points de code | workflow.test.ts:39-119,209 |
| Brouillon 390 × 844, pointeur | Refuser puis accepter le passage à B, conserver puis abandonner la saisie. Actions isolées à la resélection | workflow.test.ts:284-340 |
| Liaison 320 px, clavier | Retarder le refus puis perdre la réponse dans un autre scénario, vérifier absence de succès anticipé, confirmer après rejeu et contrôler le focus | ui.test.ts:535-590,809-843 |
| Liste vide simulée, détail réel et panneau de liaison | De 320 à 1440 px, texte CSS jusqu’à 200 %, pas de débordement constaté. Six pièces axe sur deux listes vides, détail, panneau, refus et succès | results.json, empty-axe à linked-axe |

Aucune nouvelle session interactive après retrait de la pile. Vérifications manuelles restantes, lecteur d’écran, zoom natif, focus non masqué et séquence depuis le chargement, Échap, tactile, liaison au pointeur à 390 px, double clic et noms blancs sur mobile. Restauration automatique de sélection non vérifiée. Aucune certification WCAG.

À 320 × 800, Tab et Entrée jusqu’à Edit Review puis au panneau, Cancel restitue le focus au déclencheur, refus vers l’alerte, succès vers Create New Action (ui.test.ts:474-589). Six pièces axe sans violation ni résultat incomplet (results.json), contraste Edit Project au moins 4,5 pour 1 (ui.test.ts:217).

## Registre et indépendance

[Mandat](mandat.md), [missions](missions.json), [registre 017](../../cycles/017/missions.json). Préfixe v17 et nom du rôle sans qa_ pour chaque lecteur, contextes neufs sans historique. Temps locaux approximatifs, plafond trois minutes par mission. Relecture de fichiers et Git, aucun fichier produit touché, coût et modèle exact non exposés. Registre contrôlé par python tools/workflow.py --missions avant chaque lot. Droits déclaratifs uniquement.

- 23 h 43–44, périmètre et métier établissent carte et six critères. Risque de livraison incomplète pour les fichiers non suivis.
- 23 h 44–48, régression et architecture vérifient la dérive de 052 et les responsabilités. Robustesse et sécurité confirment rejeu et droits. Performance vérifie les budgets SQL. Navigation et accessibilité préparent clavier, changements de projet et saisie.
- 23 h 48–49, couverture rapproche les scénarios, relève le risque du PATCH et la couverture incomplète du double clic. Aucune modification de test.
- 23 h 49–51, statique et nonfunctional confirment l’échec du seuil sur les 145 avertissements du périmètre restreint, dont 136 Java. Contrôles de qa_execution sous mandat parent, notamment ui17. La ligne v17execution réserve le rôle, sans nouvelle exécution ni substitution indépendante. Navigation et accessibilité reprennent leur contexte pour l’analyse de Chromium. Vague 5 sans objet.
- Revue linguistique sans écart nouveau identifié sur les lignes examinées. Trois anciens commits français 3ed8395, 7a24c1b et 0b1756e conservés. Pas de relecture exhaustive de chaque ligne des 549 fichiers. Aucune CI distante vérifiée.

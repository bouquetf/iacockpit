# Story 001 — NO GO

20 décembre 2026 à 20 h 59 (Paris), cycle 009, story/001-projets-actions, base master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD 0aba098527bc0038cee7c2df57a86408a66abe1e avec corrections locales. Six critères fonctionnels vérifiés. Les 55 avertissements IntelliJ et la preuve incomplète du profil interdisent l’intégration.

## Périmètre et décision

Comparaison Git avec l’ancêtre commun, index vide. Sources, scripts, tests et configurations du projet, y compris les ajouts locaux. Branches et révision inchangées. Les réglages .idea/gradle.xml et .idea/misc.xml, la migration H2 non suivie et les guides et archives préexistants restent distincts des corrections. Aucune conclusion sur un clone propre. Code et tests ajoutés en anglais. Conserver les trois anciens sujets de commits en français. Aucun changement de documentation fonctionnelle publié.

[Audit de 20 h 06](../2026-12-20-2006-0aba098/index.md), [plan du cycle](../../cycles/009/plan.json), [mandats](../../cycles/009/missions.json) et [reçus et commandes](../../cycles/009/suivi.md). Le GO de 17 h 49 ne comportait pas la même couverture d’inspection. M19 et M28 restent vérifiés. Aucune exclusion ajoutée.

| Mesure IDE | Avant | Après |
|---|---:|---:|
| Chemins | 121 | 128 |
| Erreurs | 19 | 0 |
| Avertissements | 149 | 51 |
| Avertissements faibles | 113 | 4 |

La collecte finale reprend les 121 chemins et sept nouveaux chemins. Les [diagnostics](../../../../../build/validation/c009-ide.json) se répartissent entre 31 tables ou colonnes, 19 lignes SQL sans source configurée, un bean CDI et quatre méthodes setUp. Les 19 lignes incluent la migration H2 locale sans branchement démontré. Les fichiers étrangers openapitools.json racine et docs/workflow-dev.html conservent séparément quatre et trois alertes au relevé initial étendu, non revérifiées. Aucun de ces sept messages n’entre dans la comparaison de la story.

## Fiches ouvertes

- Cause stable : ide.profile.coverage
- Cause stable : workflow.python.inspections
- Cause stable : ide.persistence.resolution
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Export XML complet et couverture de Project Default |
| [B09](B09.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Résoudre unittest dans le SDK Python |
| [B13](B13.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Activer le modèle Flyway et vérifier CDI |

Sur les autres causes, B08 passe de 19 à 0, B10 de 71 à 0, B11 de 36 à 0, B12 de 2 à 0, B14 de 8 à 0, B15 de 9 à 0 et B17 de 79 à 0. [Sondes négatives](../../../../../build/validation/ide040/negative-probes.json) sur copie Java avec une faute d’en-tête à la ligne 8, avertissement faible absent après correction, et sur XML avec élément inconnu. B16 résolue, installation propre sans whatwg-encoding ni script non examiné. Conserver les tâches dépendantes jusqu’à la preuve de 040. B13 passe de 45 à 51, car la requête désormais fixe compare six tables sur plusieurs lignes supplémentaires. B09 passe de 12 à 4.

## Résultats sur la révision locale

[Preuves c009-*](../../../../../build/validation/), [rapports XML](../../../../../build/test-results/test/) et [Checkstyle](../../../../../build/reports/checkstyle/). Commandes depuis la racine.

| Contrôle | Méthode | Sortie | Erreurs / avertissements |
|---|---|---|---|
| IntelliJ IU 263.9005.84, Project Default attendu | get_file_problems errorsOnly=false, 128 chemins, contre-exemples, plugins et indexation relevés | RPC | 0 / 51 + 4 faibles, export manquant |
| Gradle 9.9.4 Corretto 21.0.8 | .\gradlew.bat test ciblé puis build --continue --warning-mode all, journal c009-final.log après @Operation | 0 | 0 / 0 produit, 64 ciblés inclus dans 76 sur 10 XML |
| Checkstyle 10.26.1 et javac -Xlint:all -Werror | compileJava, compileTestJava, checkstyleMain et checkstyleTest via build | 0 | 0 / 0 sur 38 + 15 fichiers |
| Node 24.22.1 npm 11.19.1 | npm.cmd --prefix web run check puis run lint et test | 0 chacun | 0 / 0, TS 5.9.3 ESLint 10.17.0 Vitest 4.1.12, 39 sur 6 fichiers |
| npm ci local isolé et Docker Node 22.20 | c009-ci.log et c009-final-ui.log | 0 | 0 / 0, scripts revus, aucun paquet vulnérable signalé par npm ci |
| Générateur 7.28.0 | node web/scripts/generate-api.mjs, OPENAPI_URL local de production, copie B10-final2 | 0 | 0 / 0 projet, 34 fichiers identiques, dix operationId désormais explicites |
| Python 3.13.7 | python -B -m unittest discover -s avec les quatre répertoires du suivi | 0 chacun | 0 / 0, 23 tests |
| Git | git diff --check 494158bb | 0 | 0 / 0 de contenu |
| Playwright 1.66.1 | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0 | 0 / 0, 29 réussites en 21,8 s |

Notifications externes de partage de classes JVM et Byte Buddy, et avertissement de support bêta OpenAPI 3.1 propre au générateur. Aucune modification du standard ni suppression de diagnostics. Les 13 fins de fichiers Markdown ont été normalisées via génération, sans changement du TypeScript testé. La première exécution Chromium a été remplacée après ajout des noms d’opérations. Les séries ne sont pas cumulées.

## Critères et preuves

| Critère | Risque et résultat vérifié | Preuve |
|---|---|---|
| C1 | Deux projets et leurs actions créés et modifiés, valeurs persistantes après relecture | workflow.test.ts:95–175 |
| C2 | UUID inchangé, planning indépendant et réouverture interdite | ActionResourceTest.java:362,821,854 |
| C3 | Un objet partagé, principal exclusif, rejet des cibles invalides | ActionResourceTest:231,250,319 et ui.test.ts:541 |
| C4 | Passerelle, refus des accès et rejeux interdits, audit transactionnel de l’acteur, date, objet et valeurs | ActionResourceTest:436,565,651 et ProjectResourceTest:111,123,328 |
| C5 | Un gagnant concurrent, rejeu identique, conflits 409/412 et précondition absente 428 | ProjectResourceTest:46,54 et ActionResourceTest:129,285–319,368,520 |
| C6 | Pas de confirmation prématurée, reprise avec brouillon et une seule création | workflow.test.ts:37 et ui.test.ts:686,724 |

Les nouveaux tests ProjectResourceTest:363,384 confirment les refus des réponses historiques sans UUID utilisable et la sérialisation des erreurs. Les quatre mutations conservent leur précondition obligatoire.

## Parcours Chromium

[Rapport](../../../../../build/validation/iac-ui-fb4bf35e3ce3/html/index.html), [résultats](../../../../../build/validation/iac-ui-fb4bf35e3ce3/results.json) et [29 traces](../../../../../build/validation/iac-ui-fb4bf35e3ce3/artifacts/). Exécution finale en conteneurs, aucune omission, instabilité ou référence mise à jour. Toutes les lignes sont vérifiées sans anomalie observée.

| Écran, état, saisie | Étapes et attendu observé | Preuve |
|---|---|---|
| Liste vide simulée, 320×800 à 1440×900, visuel | Charger quatre tailles et comparer les références | ui.test.ts:43 |
| Fiches réelles, 1280×720, clavier et pointeur | Créer, modifier, lier et recharger, quatre 201, 200 puis 204, valeurs visibles | workflow.test.ts:3,95 trace 13975 |
| Brouillon, 390×844, clavier et pointeur | Annuler puis changer explicitement, un ajout dans Beta, Alpha intact | workflow.test.ts:37 traces 3b864 et e6af5 |
| Liaison, 320×800, clavier | Tabuler, annuler, retour au déclencheur. Après transfert concurrent, 412, focus alerte, cible invalide bloquée puis nouvelle liaison 204 | ui.test.ts:398,541, respectivement 17 et 15 assertions de focus |
| Action terminée et incidents, bureau, clavier et pointeur | Renommer sans rouvrir, conserver les valeurs après refus, reprendre une réponse perdue sans doublon | ui.test.ts:165,217,268,686,724 |
| Texte long, 320 à 1440 px | Agrandir à 200 % par CSS sans débordement | ui.test.ts:643 |

Six pièces axe relues (vide deux fois, détail, liaison, refus, succès), zéro violation et zéro contrôle incomplet. Certains tests placent le focus explicitement. Zoom natif, tactile physique, masquage intégral et annonces vocales à vérifier humainement. Aucune certification WCAG.

## Conception et risques non fonctionnels

SOLID — séparation ressources HTTP, services transactionnels, passerelle et dépôts. SecurityGateway:13–24 consomme deux interfaces substituées dans ReplayAssertions:21–37. Couplage JAX-RS dans ActionService:105–138 acceptable pour ce lot. DRY — parseurs If-Match dupliqués (ProjectResource:110 et ActionResource:160) permissifs sur les guillemets internes, aucun écrasement par révision périmée démontré. KISS et YAGNI — ActionState:9–15 fait autorité, ActionForm:84–96 protège le brouillon. Pas de nouvelle abstraction requise.

| Risque, responsable | Protocole et seuil | Observation et limites |
|---|---|---|
| Performance, qa_performance | ActionResourceTest:481–513 PostgreSQL 18.7, une suite synthétique | Deux requêtes pour 1, 10 et 100 liens, une pour le 404. Listes non paginées, p95 exploratoire non mesuré |
| Reprise, qa_robustesse | Un gagnant par révision et aucun audit résiduel, tests concurrents et rollback | Conforme, pas de coupure réelle ni de migration depuis V1.2 peuplée |
| Droits, qa_securite | Lecture, écriture et rejeu interdits, refus 403 | Conforme en Compose local. Lancement direct à isoler, application.properties:5 écoute sur toutes les interfaces avec acteur local |
| Accessibilité et compatibilité, qa_navigation et qa_accessibilite | Parcours essentiels et axe ci-dessus | Vérifiés dans Chromium uniquement |
| Maintenabilité, qa_architecture et qa_statique | Build et zéro diagnostic | Build réussi, inspections en échec |
| Supervision, qa_nonfunctional | Examiner les conflits et refus simulés | Surveiller 403, 409, 412, 428, 5xx, latences, attentes de verrou et doublons d’audit sans corps ni clés. Corrélation des logs non mesurée |


## Gouvernance et traçabilité

qa_trace confirme les mesures Java, web et IDE. qa_governance valide les déclarations, avec réserves sur les reçus et la séparation des missions. Le registre a été précisé et les reçus ajoutés. La validation indépendante a regroupé plusieurs revues dans story_validation, sous pilotage direct du coordinateur. Contrainte de ressources et limite de traçabilité des durées et coûts. Le coordinateur a effectué des corrections ciblées sur des alertes reproduites avant validation formelle du prérequis, avec des relectures distinctes. Les tâches conditionnées restent ouvertes. Relecture favorable des noms d’opérations et des assertions. Surveiller la dérive des transformations de génération en cas de changement de version et les modèles retirés du schéma.

Les agents de navigation et d’accessibilité ont confirmé les traces finales. À 320 px après le refus, l’alerte reçoit le focus et la sélection est conservée. Après 204, le focus rejoint Create New Action. Le premier relevé daté de l’environnement ne constitue pas un export complet du profil actif.

qa_synthese confirme NO GO et la clôture isolée de 049. La confirmation d’intégration appartient à l’équipe.

## Plan de reprise

Réemploi de B18 → 040, B09 → 042 et B13 → 046. Seule 040 est disponible. Les deux autres dépendent de 040. Aucune création. Les tâches 041, 043, 044, 045, 047, 048 et 050 attendent la relecture sur le profil attesté malgré la disparition des alertes correspondantes. 049 est terminée. Les quatre suites Python ont été reconfirmées dans build/validation/c009-python.log.

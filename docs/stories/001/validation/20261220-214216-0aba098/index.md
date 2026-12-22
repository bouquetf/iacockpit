# NO GO — Story 001, projets et actions

20 décembre 2026, audit à partir de 21 h 42 (Paris). Branche story/001-projets-actions, HEAD 0aba098527bc0038cee7c2df57a86408a66abe1e, base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, travail local inclus. [Story](../../story.md) · [Audit précédent](../2026-12-20-2059-0aba098/index.md) · [Mandats](missions.json).

Le serveur a validé une révision mal formée. La preuve du profil IntelliJ reste incomplète et des diagnostics persistent. La génération du client demande confirmation de la référence. Les tests de liens et de restitution restent à compléter. Aucun correctif exécuté.

- Cause stable : api.revision.invalid-etag
- Cause stable : ide.profile.coverage
- Cause stable : ide.persistence.resolution
- Cause stable : api.client.generation-source
- Cause stable : tests.workflow.visible-identities
- Cause stable : tests.links.unit

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester le profil IntelliJ |
| [M29](M29.md) | P1 | à corriger | fix_backend | Aucune | Refuser les révisions mal formées |
| [M30](M30.md) | P1 | à confirmer | fix_contrat | Aucune | Rendre la génération reproductible |
| [M31](M31.md) | P2 | à confirmer | fix_interface | Aucune | Reprendre une liaison après perte de réponse |
| [M32](M32.md) | P2 | à corriger | fix_interface | Aucune | Compléter les assertions de persistance visibles |
| [M33](M33.md) | P2 | à corriger | fix_backend | Aucune | Isoler les tests unitaires des liens |
| [B09](B09.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Confirmer la disparition des alertes Python |
| [B13](B13.md) | P1 | à corriger | fix_outillage | [B18](B18.md) | Résoudre les diagnostics de persistance |

## Périmètre et critères

Depuis la racine, git merge-base master HEAD, status --short --untracked-files=all, diff --cached, diff et diff 494158b. Six commits, 250 fichiers suivis en écart, 72 modifications hors index et seul .idea/sqldialects.xml indexé. 254 fichiers non suivis avant le registre, dont archives, tâches et guides. Inclure à la livraison les dépendances locales normalize-client.mjs, models/base.ts, creation-retry.ts et la DTD Checkstyle. Le résultat ne préjuge pas d’un clone propre. Examiner séparément le workflow, les fichiers IDE, guides et stories 015 et 030–034. Revue linguistique ciblée sans écart manifeste de code. Trois anciens sujets français 3ed8395, 7a24c1b, 0b1756e restent inchangés.

| Critère | Risque et résultat | Preuve |
|---|---|---|
| C1 | Création, consultation et modification des deux types conservées | ProjectResourceTest:214, ActionResourceTest:708, workflow.test.ts:95 |
| C2 | Identité technique stable et planning indépendant. Restitution partielle dans les assertions M32 | ActionResourceTest:823,856, workflow.test.ts:119–151 |
| C3 | Lien secondaire unique, conflit avec le principal refusé. Unités à compléter M33 | ActionResourceTest:129,250,319,708 |
| C4 | Droits et journal vérifiés, précondition invalide acceptée M29 | ProjectResourceTest:110,122,328, ActionResourceTest:437,567,653 et sonde ci-dessous |
| C5 | Un gagnant, 409 divergent, 412 périmé, 428 absent, rejeu identique après redémarrage | ProjectResourceTest:46,54, ActionResourceTest:285,368,522 |
| C6 | Pas de confirmation anticipée, reprise de création. Perte de réponse de liaison non simulée M31 | components.test.tsx:317,371,404, ui.test.ts:686,724 |

## Diagnostics et commandes

Même révision locale partout. Commandes à la racine. [Sorties](../../../../../build/validation/audit2142/), [XML Java](../../../../../build/test-results/test/) et [Checkstyle](../../../../../build/reports/checkstyle/). Les fichiers de build sont temporaires.

| Outil et méthode | Code | Erreurs / avertissements projet et résultat |
|---|---|---|
| Git diff --check 494158b | 0 | 0 / 0 de contenu, notifications locales LF vers CRLF |
| Temurin 21.0.13.1, Gradle 9.9.4, .\gradlew.bat compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all | 0 | 0 / 0, tâches à jour, Checkstyle 10.26.1 XML 38 + 15 fichiers, build/m11-java21.log |
| .\gradlew.bat test --tests '*ResourceTest' puis .\gradlew.bat build --continue --warning-mode all | 0 et 0 | 0 / 0, 42 actions + 22 projets inclus dans 76 réussites sur 10 suites, aucun ignoré, integrationTest et nativeTest sans sources. Packaging à jour puis construction Docker fraîche |
| Node 24.22.1 npm 11.19.1, npm.cmd --prefix web run check puis run lint et test | 0 chacun | 0 / 0, TS 5.9.3 ESLint 10.17.0 seuil zéro, Vitest 4.1.12 39/39 sur six suites. Vite 7.3.8 via Gradle 95 modules |
| python -B -m unittest discover -s DOSSIER, tools puis .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts | 0 chacun | 0 / 0, 3 + 12 + 4 + 4 réussites |
| IntelliJ get_file_problems errorsOnly=false, Project Default attendu, version active inconnue | RPC | [134 chemins](../../../../../build/validation/audit2142/ide.json), 1 erreur, 5 avertissements SQL, 0 faible remonté, 4 avertissements hors story openapitools.json:2. Couverture complète inconnue |
| Générateur 7.28.0 sur copie en cache, node scripts/generate-api.mjs puis git diff --no-index --ignore-cr-at-eol | 0 puis 1 | 0 / 0 de compilation, écart M30. Schéma Docker identique au JSON de generated-bytecode.jar. generation.log signale servers absent. Le fichier build/openapi/openapi.json post-tests ajoute des routes de tests, dix écarts sur copie, non retenu comme référence |
| powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, Playwright 1.66.1 | 0 | 0 / 0, 29/29 en 25,34 s, aucune omission ni instabilité, nettoyage confirmé |

Blocages initiaux du bac à sable sur verrou Gradle, esbuild, lancement du générateur et répertoires Python levés par reprise autorisée. Notifications externes de partage de classes OpenJDK et du support bêta OpenAPI 3.1 dans le générateur. Aucune exclusion ajoutée.

### Sonde de reprise et de précondition

Projet Compose auditf5fdf04011a2, PostgreSQL 17 sur volume dédié, ports retirés, appels curl depuis le conteneur app. Deux projets et une action créés (201, révision 0), PATCH (200, 1), lien secondaire (204, 2). Nouvelle clé et même révision 1 donnent 412. Après stop app db puis up -d --wait db app, les cinq commandes avec clés initiales rendent les mêmes statuts, ETag et corps. Contenu divergent 409. Avant et après, deux projets, une action, un lien, cinq audits. Dix PATCH valides de 2 à 12 puis en-tête mal formé de M29 donnent 200 et révision 13, seize audits au lieu de quinze. Observation unique. La commande englobante Python sous PowerShell finit à 1, cause non établie, malgré les sorties mesurées jusqu’au dernier appel et le retrait documenté du volume, réseau et image dans build/validation/restart2142.err. Ne pas compter cette sonde comme suite verte.

## Parcours Chromium

[Rapport HTML](../../../../../build/validation/iac-ui-c6a96c21b0b9/html/index.html), [résultats](../../../../../build/validation/iac-ui-c6a96c21b0b9/results.json), [29 traces](../../../../../build/validation/iac-ui-c6a96c21b0b9/artifacts/). Une exécution Compose isolée avec stockage réel éphémère sauf simulations indiquées. Aucune référence visuelle remplacée.

| Écran et saisie | Étapes et résultat attendu observé | Statut, gravité et preuve |
|---|---|---|
| Liste vide simulée, visuel 320×800, 390×844, 768×1024, 1440×900 | Charger sans projets, comparer images et débordement | Vérifié, aucun écart, ui.test.ts:43 |
| Détail réel au pointeur 1280×720 | Créer deux projets et leurs actions, modifier, lier et recharger deux fois, quatre 201 puis 200 et 204 | Vérifié, trace 13975, limite M32 |
| Brouillon clavier et pointeur 390×844 | Annuler puis changer de projet, conserver les valeurs dans le bon contexte | Vérifié, workflow.test.ts:37 |
| Liaison clavier 320×800 | Annuler, retrouver le déclencheur, subir un transfert concurrent, alerte après 412 puis reprise 204 et focus sur le titre de création | Vérifié, 17 et 15 assertions, trace 54bf9 et ui.test.ts:398,603–627 |
| Édition et incidents, bureau clavier et pointeur | Deux sessions 200→412→200, conserver les champs, rejouer une création perdue | Vérifié, ui.test.ts:217,686,724. Coupure après liaison non vérifiée, P2 M31 |
| Texte long de 320 à 1440 px | Agrandir à 200 % via CSS sans débordement | Vérifié, ui.test.ts:643 |

Six pièces axe relues, zéro violation et zéro contrôle incomplet. Vérification humaine restante pour zoom natif, focus intégralement visible, tactile et annonces vocales. Aucune certification WCAG.

## Conception et risques non fonctionnels

SOLID et KISS — ActorProvider:3 et AuthorizationService:5 offrent des contrats courts substituables via CDI. ActionService:105–179 concentre transitions, planification et audit, avec dépendances Panache et Jackson. Isoler la planification à sa prochaine évolution si les branches augmentent. DRY — serveur responsable des états, filtrage ergonomique dans ProjectEditor.tsx:63. La duplication des parseurs est associée à M29. YAGNI — pas de couche générique supplémentaire justifiée.

| Famille et revue | Protocole, seuil et résultat |
|---|---|
| Performance m7 | ActionResourceTest:480–516, une suite synthétique, deux requêtes pour 1, 10 et 100 liens, une pour le 404. Conforme. Explorer séparément les lectures par projet sur PATCH, ActionService:62–69, et les listes sans pagination. Pas de SLO p95 fixé |
| Robustesse m5 | Concurrence et rollback ActionResourceTest:129,285–355,653, un gagnant sans audit parasite. Reprise réelle ci-dessus. Migration V1.2 peuplée non simulée |
| Confidentialité m6 | Refus lecture, écriture et rejeu testés. Compose publie sur loopback. Réserver le lancement direct à un environnement isolé, application.properties:5 écoute sur toutes les interfaces avec acteur local. Pas de scanner de dépendances externe |
| Accessibilité m14–15 | Chromium seul, parcours et limites ci-dessus |
| Maintenabilité m4 et m11 | Build et lint réussis. Seuil zéro diagnostic non atteint. Contrat M30 à arbitrer |
| Supervision m13 | Suivre 403, 409, 412, 428, 5xx, attentes SQL, latences et doublons d’audit sans corps ni clés. Corrélation des journaux non mesurée |

## Traçabilité et mandats

m16 confirme la matrice et la distinction entre rejeu à clé constante et seconde commande. De 20 h 06 à 20 h 59 puis maintenant, B13 passe de 45 à 51 puis six diagnostics dont une erreur. B09 passe de douze à quatre puis zéro remonté, sans clôture avant B18. B08, B10–12, B14–15 et B17 ne ressortent pas dans le relevé courant. B16 et les alertes historiques hors périmètre ne sont pas requalifiées. M19 est couvert par le transfert concurrent, M28 par les tests du client. L’ancienne observation sur les guillemets devient M29 après reproduction. La comparaison de génération précédente ne suffit plus pour M30.

m17 valide les déclarations, avec indépendance limitée par trois places réutilisées. m18 recommande NO GO, confirmé par le coordinateur. Aucune autocertification de correction. Modèles et coûts individuels non exposés. Créneaux approximatifs Paris, plafond de 15 minutes par mandat. Lecture seule Git et fichiers, aucune écriture produit. Les sorties de build et pièces locales restent séparées.

| Créneau et durée approximative | Missions et contexte | Outils et reçu |
|---|---|---|
| 21 h 42–43, 1 min | m1 map, m2 criteria | Git et lecture story/tâches, périmètre et C1–6 |
| 21 h 43–45, 2 min | m3 reg, m4 map, m5 criteria, m6 reg, m7 map, m8 criteria, m9 reg, m10 map | Contrat, architecture, panne, droits, performance, préparation UI et matrice en lecture |
| 21 h 45–51, 6 min | m11 map, m12 criteria, m13 reg | Gradle, npm, Docker, rapports et analyse NFR. Coordinateur en complément pour IDE, Python, génération et reprise |
| 21 h 51–54, 3 min | m14 criteria, m15 reg, m17 map, m16 reg et m18 criteria | Traces, axe, registre, XML et avis ci-dessus. Gouvernance commencée avant la fin de la traçabilité |
| Depuis 21 h 54 | m19 map | Planification documentaire uniquement, contrôle ci-dessous |

Aucune livraison, modification de guide, de test, de source ou d’historique. La décision d’intégration revient à l’équipe.

## Plan de reprise

m19 terminé vers 21 h 56 (environ deux minutes). Réemploi de B18 → 040, B09 → 042 et B13 → 046. Les deux dernières dépendent de 040. Créations M29 → 051, M30 → 052, M31 → 053, M32 → 054 et M33 → 055, avec exemples HTTP pour 051 à 053. Les tâches 054 et 055 sont limitées aux tests, attribuées aux spécialistes interface et backend après refus du profil générique par le planificateur, avec relecture qa_couverture.

Première tâche disponible 040. Les tâches 051 à 055 sont également indépendantes de 040. Le contrôle strict ordonne les fiches courantes 040, 042, 046, 051, 052, 053, 054, 055. Les tâches historiques 041, 043, 044, 045, 047, 048 et 050 restent conditionnées à 040. Aucun changement de statut.

Depuis la racine, python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261220-214216-0aba098/index.md --strict, python .agents/skills/story-loop-fr/scripts/cycle.py plan 001 et python tools/workflow.py --missions docs/stories/001/validation/20261220-214216-0aba098/missions.json réussissent (0). État Git comparé au relevé initial, seuls ce dossier et les huit fichiers de planification ont été ajoutés.

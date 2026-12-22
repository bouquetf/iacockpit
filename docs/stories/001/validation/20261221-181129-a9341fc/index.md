# Story 001 — Audit UI du cycle 012 — NO GO

21 décembre 2026, F:/work/Current/dev/iacockpit, story/001-projets-actions. Base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 avec travail local. [Story](../../story.md), [seuils](../../cycles/012/qualite.md), [suivi](../../cycles/012/suivi.md), [édition précédente](../20261221-161835-a9341fc/index.md).

Les parcours essentiels passent. Le contrôle qualité échoue sur les diagnostics IDE et la validation Hibernate du journal. Un export complet actualisé manque après six changements. Les alertes ne sont pas toutes des défauts d’exécution. Les contrôles bloqués et la distinction des versions sont détaillés ci-dessous.

- Cause stable : ide.profile.coverage
- Cause stable : api.generated.inspections
- Cause stable : web.typescript.inspections
- Cause stable : gradle.tasks.description
- Cause stable : ide.persistence.resolution
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : ide.http.environment
- Cause stable : ide.http.response-header-access
- Cause stable : audit.id.schema-type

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
| [M37](M37.md) | P1 | à corriger | fix_backend | Aucune | Aligner le type de l’identifiant du journal |
| [M38](M38.md) | P2 | à corriger | fix_accessibilite | Aucune | Rendre lisibles les boutons ghost au survol |

## Périmètre et méthode

git status --short --untracked-files=all, diff index, travail courant et comparaison à la base. 551 fichiers suivis dans la comparaison brute initiale, y compris les travaux étrangers. Seul .idea/db-forest-config.xml est indexé. Profil Project_Default.xml modifié extérieurement. Plan, spécifications, autres stories, ADR et guide workflow locaux exclus. Six suppressions sous story/ correspondent à des renommages à contenu égal (040, 041, 042, 050 avec exemple, 054). Conserver le travail local.

Périmètre fonctionnel complet, depuis App et les formulaires jusqu’aux ressources, passerelle, services et PostgreSQL, y compris clients, contrôles et packaging. Sur 71 fichiers web ajoutés dans les commits, 34 générés et quatre références visuelles. Delta applicatif local de 19 fichiers dont quatre hors suivi, IfMatch.java, LocalBindingTest.java, ActionServiceTest.java et generation.test.mjs. Inclure ces quatre fichiers pour reproduire les résultats. Sous build/validation, correctifs001-012.patch SHA-256 0bdf5e2f3b0767b036d5e4e90a2a0d6f538b2f03bc9f83889760034ac728abe6. Aucun changement de code pendant l’audit. Revue linguistique partielle, ajouts applicatifs examinés en anglais. Docstring française préexistante dans .agents/skills/story-loop-fr/scripts/cycle.py:1 à signaler au responsable du workflow. Commit documentaire 0aba098 de la story 030 hors cible. Sujets historiques français 3ed8395, 7a24c1b et 0b1756e à conserver en l’état.

## Matrice métier et risques non fonctionnels

| Critère et scénario | Oracle et observation | Preuves |
| --- | --- | --- |
| C1 projets et actions, édition puis recharge | Deux projets distincts, saisies conservées après resélection. Vérifié | ProjectDetail.tsx:85-125, workflow.test.ts:95-173 |
| C2 identité et échéances | Les UUID et états restent visibles, le serveur distingue état et planification. Vérifié | workflow.test.ts:114-173, ActionResourceTest:882 et ActionServiceTest |
| C3 A lié à B | Une seule occurrence du même UUID, projet principal conservé. Vérifié, dédoublonnage également contrôlé côté service | workflow.test.ts:174-191, ActionResourceTest:526-535 |
| C4 autorisation avant rejeu | Six commandes rejouées avec acteur étranger, 403 sans ETag, Location ni données privées. Les six tables restent intactes. Rejeu local inchangé. Huit couples permis | DefaultGatewayTest:68-129, DenyAllAuthorizationService:16-23, rights012 |
| C4 audit et atomicité | Écriture horodatée avec acteur, ressource et changements, rollback testé. Validation du type de clé en échec M37 | AuditService:17-22, ActionResourceTest:483,618,679 et host012 |
| C5 perte 204, concurrence et révision | Même clé et révision, un seul incrément. 409 si contenu divergent, 428 sans révision, 412 périmé sans écrasement. Vérifié | ui.test.ts:469-524,635-698, ProjectResourceTest et ActionResourceTest. sql011.txt:2 prouve historiquement un lien et un audit, sans recomptage SQL en 012 |
| C6 attente, refus et confirmation | Brouillon conservé, pas de succès après perte, confirmation et focus après rejeu. Vérifié | action-form.test.tsx:72,175,206 et ui.test.ts:500-519 |
| Performance locale | Deux requêtes préparées pour 1, 10 et 100 liens avec et sans inclusion, une pour 404. Assertions satisfaites. Aucune exigence p95 | ActionResourceTest:509-541, statistiques Hibernate |
| Reprise et stockage | Flyway et rejeu testés. Redémarrage sur volume observé historiquement en 2142 avec commande globale en échec. Pas de preuve neuve de restauration ou de redémarrage du volume, hors seuils 010 à 012 | FlywayMigrationTest, [audit antérieur](../20261220-214216-0aba098/index.md), restart2142.err |
| Confidentialité et exploitation | Identité locale fixe, titres dans audit à réserver à l’utilisateur. Suivre attentes de verrou, 409, 412 et rejeux sans copier de contenu, pas de nouvel audit réseau | LocalActorProvider:11-19, ActionService:97 et IdempotencyService:45-47 |
| Portabilité et UI | Compilation et paquet locaux réussis, contrôle IDE incomplet. Chromium isolé seul, détails ci-dessous | host012/build.log, ide012 et ui012.log |

## Conception et régression

SRP et KISS, ActionForm.tsx:82-168 regroupe reprise 412, création, modification et lien. Une perte de réponse PATCH peut conduire à un 412 évitable avec la nouvelle clé, sans écrasement établi. DRY et OCP, les transitions de ProjectStatus et ActionState sont répétées dans les formulaires. Le serveur reste autoritaire, comparer les couples d’états si ces règles évoluent. ISP, LSP et DIP, SecurityGateway:23 dépend du contrat ciblé AuthorizationService, la politique locale est substituable malgré le nom historique DenyAllAuthorizationService. YAGNI, aucune nouvelle abstraction justifiée. La ressource délègue au service transactionnel, le verrou par clé précède le rejeu sous contrôle des droits. Clés historiques sans acteur réservées avec 404, ProjectResourceTest:95. IfMatch.java:8-23 refuse les guillemets internes, conserve les formats générés.

Hors critères figés, étudier la confirmation historique d’un lien si un DELETE concurrent intervient entre 204 perdu et rejeu (ActionService:203-251 et ProjectDetail:145). La commande est bien enregistrée, le rejeu ne doit pas annuler le retrait. Une réponse 202 serait également acceptée par runtime.ts:135 mais le serveur courant ne la produit pas pour cette commande. Acteur nul hors fournisseur actuel, risque de 500 dans SecurityGateway:24. Ces hypothèses ne prouvent aucune violation de C6 ou de C4. En cas de croissance, distinguer la lecture bornée en requêtes et le coût mémoire linéaire en actions. Le contrôle des projets liés avant mutation reste proportionnel au nombre de liens (ActionService:62-69). Mesurer sur 10, 100 puis 1 000 liens avant de grouper les lectures ou de paginer.

## Contrôles sur la révision locale

Commandes à la racine, journaux sous build/validation. Sorties de processus d’après les reçus du cycle, vérifiées par recoupement des rapports. Les tests ne sont pas additionnés entre passages.

| Outil et portée | Méthode et sortie | Erreurs / avertissements, résultat et preuve |
| --- | --- | --- |
| Java 21, Gradle 9.9.4 | `.\gradlew.bat build --warning-mode all` 0 | 0 / 0 projet. host012/build.log, 90 s, 12 tâches exécutées sur 18. compileJava à jour, compileTestJava exécutée, 96 tests, paquet Quarkus. integrationTest et nativeTest sans sources. build012.log initial en cache |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest via build, 0 | 0 / 0, build/reports/checkstyle/{main,test}.xml |
| TypeScript 5.9.3 et ESLint 10.17.0 | npm.cmd --prefix web run check puis run lint, 0 chacun | 0 / 0, seuil ESLint zéro. web012-*.log puis t44c012 |
| Vitest 4.1.12 et Vite 7.3.8 | npm.cmd --prefix web test puis run build, 0 chacun | 0 / 0 projet, 45 tests initiaux, 47 après 044 malgré un premier EPERM, t44c012/test-retry.log. Build web final inclus dans host012 |
| Python, version non relevée | python -B -m unittest discover -s DOSSIER, quatre codes 0 | 0 / inconnus. 3 + 12 + 4 + 4 dans tools, .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts. python012-1 à 4.log |
| OpenAPI Generator 7.28.0 | Comparaison des deux sorties isolées api010/finalA et finalB au client, sonde Node 0 | 34 fichiers identiques, quatre erreurs TS2741 attendues sans ifMatch, zéro avec. Pas de nouvelle génération ni de requêtes HTTP de 043. Avertissements IDE B10 |
| Quarkus dev et PostgreSQL 17 | Démarrages avant et après 060, codes de fin inconnus, docker compose config --quiet 0 | Même erreur de schéma deux fois, avertissements non comptés. host012/dev-{before,after}.log. Ne pas exécuter le SQL proposé |
| Chromium Playwright | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, unique passage ui12, 0 | 0 échec, 30 succès en 23,1 s. ui012.log, ui012-network.txt, iac-ui-4439b0c9c04a/results.json, html/index.html et artifacts. Application healthy, aucune publication, retrait des conteneurs et du réseau attesté |
| IntelliJ Project Default, plugins 263.9005.84 | Inspect Code Whole project avec tests, code IDE inconnu, python build/validation/ide012/compare.py 0 | Échec. Sur 157 chemins, une erreur, 436 avertissements, trois faibles. 322 TYPO et 14 GRAMMAR_ERROR distincts, à examiner avec les langues du projet, aucune assimilation à des erreurs de compilation |

Partage de classes limité par la JVM après extension du chemin bootstrap et normalisation Git CRLF isolés des diagnostics du projet. Les sorties de tests contiennent des refus attendus. La notification Hibernate en développement concerne le schéma effectivement utilisé.

## Inspections et rapprochement

[040](../../cycles/012/task-040.md) établit B18 pour le premier état. Projet temurin-25, langage et compilation Java 21. Indexation terminée à 16 h 34, inspection de 17 h 31 min 25 à 17 h 33 min 02. ide010/export contient 49 XML dont .descriptions.xml. Portée confirmée avec tests, 121 chemins initiaux inclus dans les 157, 93 avec problèmes XML, 64 silencieux sans attestation individuelle. ide012/summary.json et comparison.json, 268 correspondances normalisées. Empreintes du profil local a8c3a0f7 et HEAD e52b2c3d distinctes, différence customHeadersEnabled préservée. Les témoins witness012 détectent quatre erreurs XML et une alerte faible sur Idempotency-Kye puis zéro. Ne pas déduire une identité intégrale des profils.

Sur les 436 avertissements, 264 variables HTTP, 35 symboles JS dont deux tests remplacés, 113 unused declaration, 23 unused et un SameReturnValue (GatewayTestResource.java:14, réponse constante du témoin à vérifier en B14). Les diagnostics linguistiques relèvent des dictionnaires et de la revue éditoriale. Examiner les termes métier et les textes localisés séparément, sans désactiver les règles. B13 distingue l’erreur XML de la fonction signalée uniquement à la volée. B08, B09 et les en-têtes HTTP des tâches 041, 042 et 050 ont une contre-preuve favorable. Identités visibles vérifiées en 054.

L’export demandé après modification doit couvrir les deux tests de contrat de 044, DenyAllAuthorizationService et DefaultGatewayTest de 059, application.properties et LocalBindingTest de 060. get_file_problems errorsOnly=false n’a remonté aucun diagnostic sur ces six fichiers. Contrôle global bloqué pour ces trois tâches. Refaire Inspect Code sur l’état final avec profil versionné, projet entier et tests, après indexation, conserver versions, empreintes et sévérités. Aucune nouvelle correction de 040.

M35 corrigé fonctionnellement, [059](../../cycles/012/task-059.md). Quatre échecs sur treize avant, puis 83 succès ciblés et 95 au build. M36 corrigé fonctionnellement, [060](../../cycles/012/task-060.md). Test rouge sur 0.0.0.0 puis vert. Avant, écoute générale en réseau Docker interne. Après, Windows uniquement 127.0.0.1:55501 sans surcharge host, PID 84520, socket-after.txt. Systèmes différents, port aléatoire. Compose conserve l’accès interne et le scénario UI passe sans publication. Ces résultats ne valent pas clôture des prompts.

M29, M30, M31 et M33, corrections conservées selon les reçus 051, 052, 053 et 055. Clôtures en attente des diagnostics B10, B14, B15 et B19 selon les fichiers. Aucun changement de contrat ni nouvelle anomalie démontrée sur ces quatre causes.

## Navigation et accessibilité

Chromium, preuves du passage isolé, sans nouvelle exécution. Aucun parcours essentiel en échec ni bloqué. La pile a été retirée. Pas de nouvelle exploration sur l’hôte.

| Écran et saisie | Étapes et résultat attendu | Observation et preuve |
| --- | --- | --- |
| Détail 1280 × 720 au pointeur | Deux projets, deux actions, modifier, recharger et resélectionner | Vérifié, 17 clics et deux recharges, UUID et IN_PROGRESS conservés, lien unique visible. Trace workflow 13975 |
| Brouillon 390 × 844 au pointeur | Refuser le changement puis accepter vers B | Vérifié, saisie gardée puis formulaire vide, un POST sur B. Save Action et Cancel visibles sans survol. Trace workflow e6af5 |
| Lien 320 × 800 au clavier | Perdre le 204 après enregistrement et réessayer à l’identique | Vérifié, aucun succès anticipé, confirmation et focus, une occurrence. Écriture réelle, liste de sélection contrôlée. ui.test.ts:469-524 |
| Conflit de révision | Modifier depuis deux sessions, recharger la version distante puis confirmer explicitement | Vérifié, 412, brouillon conservé et nouvelle révision. ui.test.ts:94-123,635-698 |
| Identifiants longs, largeur 320, 390, 768 et 1440 × 900 | Vérifier les débordements à 100 et 200 % CSS | Vérifié, document à la largeur de la fenêtre et éléments examinés non tronqués. Trace 0d642, ui.test.ts:700-737 |

Les captures de liste vide et les refus UI 403 utilisent des réponses simulées. La persistance des parcours principaux utilise PostgreSQL. Historique par panneau non applicable, sélection à refaire après recharge. Restent manuels le zoom natif, les annonces au lecteur d’écran, les cibles tactiles et le double clic physique. Aucune certification WCAG.

À 320 × 800, Tab vers Alpha, Entrée puis quatre Tab, Edit Review, Entrée, Edit Action puis quatre Tab vers Link. Annulation avec retour au déclencheur, Maj+Tab vers Save Action, flèche bas puis confirmation. Après refus simulé, alerte focalisée et sélection conservée. Après 204, focus sur Create New Action. Voir ui.test.ts:403-466. Le rejeu commence avec locator.press susceptible de déplacer le focus. Masquage complet et touches Échap et Espace dans les dialogues natifs non établis. Six pièces axe sans violation ni contrôle incomplet, listes vides à 320 et 1440, détail, rattachement, refus et succès. Contraste modérément insuffisant au survol actif, 4,26:1 calculé dans index.css:72-80 pour 4,5:1 attendu. Rendu à confirmer, voir M38.

## Avis indépendants et reçus

[Registre](missions.json) et [cycle 012](../../cycles/012/missions.json). Missions de lecture sur la révision indiquée, validées par python tools/workflow.py --missions avant lancement et avant verdict. Objectif de chaque rôle et résultats détaillés dans les rubriques précédentes. Contextes neufs sans historique, puis reprise des deux lecteurs UI. Outils Git, PowerShell, Python, lecture des sources, traces et rapports. Horaires locaux approximatifs, plafond individuel trois minutes, durées fines, modèles et coûts non exposés. Aucun fichier produit confié aux relecteurs.

- 18 h 11–13, perimetre et metier, cartographie et critères. 18 h 13–17, navigation et accessibilite, architecture et regression, robustesse et securite, performance puis couverture. Risques hors critères maintenus en observations.
- 18 h 17–20, statique et nonfunctional défavorables sur l’IDE. qa_execution déjà confiée à ui12 dans le registre du cycle, contrôles généraux coordonnés par le parent. Relecture des rapports sans répétition des suites. navigation4 et accessibilite4 sur le passage réel, contraste confirmé par second calcul 4,26084. Vague 5 sans objet.
- 18 h 20–22, trace défavorable sur la fraîcheur et le type de clé, passage de 29/30 en 010 à 30/30 en 011 et 012. governance défavorable à la clôture IDE. Auteurs et relecteurs distincts pour les corrections, aucune sortie de mandat établie. Les registres déclaratifs ne certifient pas les appels externes ni les coûts. Première tentative du cycle autorisé, aucune boucle dans cette mission.
- Vers 18 h 22, synthese recommande NO GO sur M37 et l’inspection IDE. Le coordinateur confirme sur les journaux de développement, les 12 XML de test (96 succès sans omission), les XML Checkstyle (39 fichiers principaux et 17 de test sans violation) et les contrôles de révision. ESLint exclut le client généré, examiné séparément. P0 pour l’export global mutualisé entre 044, 059 et 060, précisé en B11. L’état chiffré final des inspections reste inconnu.

## Planification et contrôle strict

Vers 18 h 23–24, planification a rédigé uniquement deux nouveaux prompts, sans dépendance entre eux ni modification d’API. Le contrôle initial avait retrouvé huit tâches et proposé 061. Les anciens prompts et leurs liens sont préservés.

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
| M37 | 061 | Création | Aucun | fix_backend et qa_robustesse |
| M38 | 062 | Création | Aucun | fix_accessibilite et qa_accessibilite |

Première tâche disponible 043, qualification des usages publics du client généré. L’export complet demeure indispensable pour les clôtures 044, 059 et 060. Reprendre 061 sur le seul type de la clé du journal, sans modification des autres colonnes. Mesurer le rendu réel avant toute intervention en 062. Aucun nouvel exemple HTTP requis. Vérification statique des profils, dépendances, signatures, commandes et exemples existants, sans nouvelle requête.

`python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261221-181129-a9341fc/index.md --strict` renvoie 0. Ordre des dix fiches, 043, 044, 045, 046, 047, 048, 057, 058, 061, 062. Suivent dans ce contrôle les six prompts encore ouverts hors tableau, 051, 052, 053, 055, 059, 060. Prochain numéro 063.

`python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` renvoie 0. Ordre global du plan et disponibilité mécanique, 043, 044, 045, 046, 047, 048, 051, 052, 057, 058, 059, 060, 061, 053, 055, 062. Le plan global tient compte de la priorité de tous les prompts. Aucun cycle ni correction lancé.

Contrôle Git final, HEAD et index inchangés, application du patch inverse à blanc réussie. Seules écritures de cette mission, douze fichiers de cette édition et deux prompts. Aucun changement de branche, commit, mise en ligne ou nettoyage.

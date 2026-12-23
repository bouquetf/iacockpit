# Cycle 009

Reprise demandée après restitution du cycle 008, sur la base de [l’audit du 20 décembre](../../validation/2026-12-20-2006-0aba098/index.md). Branche story/001-projets-actions, 0aba098, base master 494158bb, parcours Chromium isolés. Conserver les 237 entrées initiales, notamment .idea, guides, ia/skills, migration H2 locale et travaux non suivis. Aucun commit.

## Conception et stratégie

Conserver le contrat, les droits et la persistance du lot 1. Traiter les dépendances de test avec npm et le verrou. Corriger les sources du générateur ou sa configuration uniquement. Préserver les contrôles négatifs. Distinguer résolution de l’environnement IDE, code et messages du build. Référence de conception et matrice C1–C6 dans l’audit. Zéro erreur ou avertissement, y compris faible. Vérifier 2 requêtes pour 1, 10 et 100 liens, refus, concurrence, clavier et axe. Gradle JDK 21, checkstyle, npm check/lint/test, build et script UI en série. Un auteur produit par espace, une reprise ciblée par tâche, 20 minutes par mandat. Plan initial 040–050.

## Journal

Clôture prévue de 049 uniquement après vérification de son empreinte et de la disponibilité de task-049-done.md. Suite finale iac-ui-fb4bf35e3ce3 code 0, 29 réussites en 21,8 s et six analyses axe complètes. Réinspection du lanceur et des ressources après les corrections. git diff --check 494158bb code 0. Les dix autres tâches restent ouvertes.

État final communiqué pour la synthèse, task-049-done.md confirmé. [Nouvel index](../../validation/2026-12-20-2059-0aba098/index.md). La dernière exécution du navigateur a remplacé la précédente et les quatre suites Python ont été archivées dans c009-python.log.

### Contrôles communs aux reçus

Racine du dépôt, état local 0aba098. Les contrôles hors bac concernent les temporaires Python, le cache npm et ses processus, Gradle et Docker isolé. Modèles et coûts non exposés. Sessions d’auteur et de relecture distinctes. Les interventions du coordinateur entre deux auteurs complètent la configuration, les sondes et le guide. Les durées individuelles ne sont disponibles qu’approximativement. Aucun commit.

- `python -B -m unittest discover -s DOSSIER` code 0 pour tools, .agents/skills/story-loop-fr/scripts, .agents/skills/story-docs/scripts et ia/skills/story-docs/scripts. 3 + 12 + 4 + 4.
- `npm.cmd --prefix web explain whatwg-encoding` code 0 avant et 1 après, paquet absent. `npm.cmd --prefix build/validation/c009-install/web ci --offline --no-audit --no-fund` puis install-scripts ls, codes 0. Installation isolée sans message de dépréciation, npm ci Docker avec audit. npm.cmd --prefix web run check, run lint et test, codes 0. Lint rejoué après normalisation des treize fichiers Markdown. Aucune modification du TypeScript généré pendant cette dernière passe.
- `node web/scripts/generate-api.mjs` avec OPENAPI_URL contenant le schéma local de production, puis même exécution dans build/B10-final2, codes 0. 34 fichiers identiques. Opérations nommées, notification externe de support bêta OpenAPI 3.1.
- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest' --warning-mode all` 64 réussites puis `.\gradlew.bat build --continue --warning-mode all` deux fois, dont une après les annotations OpenAPI. Codes 0. 76 tests et Checkstyle 38 + 15 fichiers propres. Rapports XML build/test-results/test et build/reports/checkstyle.
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` code 0, première révision iac-ui-c1fdbc280595 remplacée pour la décision par la nouvelle exécution après modification du contrat. Nouvelle révision iac-ui-fb4bf35e3ce3 en cours avant clôture de la seule tâche autonome 049.
- IDE get_file_problems errorsOnly=false, sans code shell. Voir build/validation/c009-ide.json. Les preuves hors périmètre sur openapitools.json racine et docs/workflow-dev.html non suivis sont conservées séparément dans ide040. Les modifications du parent sont relues séparément. La limite du client et le pilotage direct ont conduit à regrouper les revues de la validation dans audit009, avec contrôles spécialisés séparés. Aucune autocertification.

Contrôle 040 de l’environnement, réalisation indépendante 049 sur les manifests npm. Preuve initiale audit2006-ide.json. Prochaine étape, relecture des mesures et du verrou.

Le relevé 040 confirme les 281 diagnostics sur les 121 fichiers. SDK, plugins et indexation relevés dans build/validation/ide040. Profil confirmé par la sonde Java du coordinateur après ajout de l’en-tête. Export XML complet manquant. Les tâches conditionnées restent ouvertes. Sur demande directe de correction et d’adaptation du workflow, interventions ciblées sur les constats reproduits sans attendre cet export, sans requalifier le plan. Relecture indépendante du verrou et du front, 39 tests verts et lint et typage sans erreur. Génération en copie identique sur 34 fichiers. Sonde DTD négative concluante. Relecture Java en cours avant Gradle puis Compose.

## Reprise du 20 décembre 2026 à 21 h 28 (Paris)

Demande explicite après configuration de la connexion IntelliJ. Le bilan 009 et l’index de 20 h 59 restent historiques. Même branche story/001-projets-actions, HEAD 0aba098, master 494158bb, index vide, 327 entrées locales au départ. Précontrôle du déblocage de 040 avant toute nouvelle série. Aucun accès à la production, aucune migration lancée. Registre contrôlé avec python tools/workflow.py --missions docs/stories/001/cycles/009/missions.json avant les missions, code 0 après déclaration du dossier de preuves autorisé. Agents en contexte séparé, modèles et coûts non communiqués. Aucun fichier produit touché.

- reload009 (fix_outillage, vers 21 h 29–30). Vérification par javap des noms, identifiants et format de .idea/sqldialects.xml. Aucun défaut de configuration reproduit. SqlDialectInspection fonctionne à la volée, son absence en traitement par lot ne prouve rien à elle seule.
- static009 (qa_statique, vers 21 h 30–32). Relecture des 21 chemins de pgsql-inspections.json, de pgsql-build.log et des XML du build. 76 succès Java sur 10 suites dont FlywayMigrationTest après modification, Checkstyle sans diagnostic sur 38 + 15 fichiers. Python 3.13.7, python -B -m unittest discover -s sur les quatre répertoires, 3 + 12 + 4 + 4 succès, codes 0 après reprise de trois suites hors bac à sable pour les dossiers temporaires. Pas de nouveau build ni de nouvelle validation UI.
- dialect009 (qa_trace, vers 21 h 34–35). Vérification indépendante des empreintes, chemins, rapports et limites de la sonde ci-dessous.

Le coordinateur a lancé inspect.bat sur copie sans sources de données, avec IDEA_PROPERTIES et IDEA_VM_OPTIONS propres à chaque environnement isolé. Dans build/validation/probe009, project contient les cinq SQL avec un SELECT de contrôle ajouté uniquement sur copie. inspect.log atteste IU-263.9005.84 et Project Default, code 0. report/SqlResolveInspection.xml donne PostgreSQL pour V1.0.0 à V1.3.0 et H2 pour V9.9.9 aux lignes de sonde 10, 26, 34, 4 et 5 respectivement. Chaque table inconnue produit une erreur, chaque colonne inconnue un avertissement faible. Neuf références hors sonde restent non résolues sans schéma. Les scripts ne sont pas exécutés. La copie de V9.9.9 ne fait pas partie des migrations de production.

La connexion validée par l’utilisateur ne prouve pas la version Flyway déployée. IdempotencyKey.java ligne 16 attend actor_id, V1.3.0__idempotency_actor.sql ligne 2 l’ajoute. La vérification JDBC sur base de test réussit. Aucune modification du mapping, de la migration ou du profil. L’application de V1.3.0 en production demande une autorisation distincte.

À 21 h 37, [relevé du projet actif](../../../../../build/validation/c009-resume-ide.json) par get_file_problems errorsOnly=false. 128 réponses, dont 127 chemins historiques et .idea/sqldialects.xml en remplacement de .idea/sqlDataSources.xml absent. 122 sans diagnostic, 5 WARNING en ligne 1 des SQL et 1 ERROR sur actor_id. Aucun avertissement faible. Les six diagnostics ont été reconfirmés après constat de l’ajout de .idea/sqldialects.xml à l’index par une opération extérieure à la mission. Contenu inchangé et index préservé. git diff --check et validation du registre réussis.

La fenêtre du projet ne figure pas parmi les fenêtres accessibles et reload_project est indisponible. Dans build/validation/isol009, inspect.log et modules.log montrent deux inspections partielles sur copie, arrêtées par le coordinateur après délais répétés du service TypeScript, y compris avec les dépendances web locales et un module Java de test. retry.log indique aussi une tentative sans module exploitable. Les codes du lanceur ne certifient pas la fin de ces inspections. Aucune instance utilisateur arrêtée. Seule la sonde SQL a un export terminé. Le modèle de la copie ne reproduit pas les modules Gradle du projet actif.

Maintien de la pause 009, NO GO. B18 exige toujours un export XML complet d’Inspect Code avec Project Default, avertissements faibles inclus, sur le projet rechargé avec ses modules. Recontrôler alors les six chemins à la volée. Aucun nouveau cycle, aucune clôture ni publication.

# NO GO — Story 001, projets et actions

Le 20 décembre 2026 à partir de 20 h 06 (Paris), branche story/001-projets-actions, base master, ancêtre 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD 0aba098527bc0038cee7c2df57a86408a66abe1e avec état local. Six critères vérifiés. La grille qualité bloque l’intégration sur les diagnostics IDE, la couverture du profil et la dépréciation npm. Les alertes ne démontrent pas à elles seules une régression métier.

## Périmètre et traçabilité

Git branch, rev-parse, merge-base, status --short --untracked-files=all, diff --cached, diff et diff 494158bb consultés. Index Git vide, 228 ajouts et 19 modifications suivis. Huit modifications locales (.idea, guide et cinq skills ia). Parmi les 203 fichiers initialement non suivis, tâches 005–039, anciens cycles, validations, guide fonctionnel, changelog, openapitools.json et src/test/resources/db/test-migration/V9.9.9__fix_h2.sql. Aucun branchement explicite trouvé pour cette migration H2. Résultats du worktree, pas d’un clone propre. Empreinte de la liste des statuts hors livrables e94de574f56ccb3c31cc0ae94ac8e68a4fb19b5e. Ni sources ni tests modifiés pendant cet audit.

Hors produit, revue séparée des évolutions CI, workflow et IDE. Diagnostic français dans .agents/skills/story-loop-fr/scripts/cycle.py:53 et sujets historiques 3ed8395, 7a24c1b, 0b1756e. Harmoniser le script dans son chantier et utiliser l’anglais pour tout nouveau code, test, commentaire et commit. Ne pas réécrire les commits. Aucun écart linguistique produit confirmé.

## Critères et preuves

| Critère | Risque et résultat vérifié | Preuve |
|---|---|---|
| C1 | Deux projets et leurs actions créés et modifiés, valeurs persistantes après relecture | workflow.test.ts:95–175 |
| C2 | UUID inchangé, planning indépendant et réouverture interdite | ActionResourceTest.java:362,821,854 |
| C3 | Un objet partagé, principal exclusif, rejet des cibles invalides | ActionResourceTest:231,250,319 et ui.test.ts:541 |
| C4 | Passerelle, refus des accès et rejeux interdits, audit transactionnel de l’acteur, date, objet et valeurs | ActionResourceTest:436,565,651 et ProjectResourceTest:111,123,328 |
| C5 | Un gagnant concurrent, rejeu identique, conflits 409/412 et précondition absente 428 | ProjectResourceTest:46,54 et ActionResourceTest:129,285–319,368,520 |
| C6 | Pas de confirmation prématurée, reprise avec brouillon et une seule création | workflow.test.ts:37 et ui.test.ts:686,724 |

[Audit précédent](../2026-12-20-1749-494158b/index.md) sans fiche ouverte. Les corrections de M19 et M28 de [17 h 19](../2026-12-20-1719-494158b/index.md) restent vérifiées par le transfert concurrent et les quatre If-Match obligatoires du schéma de test (PATCH projet/action et POST/DELETE liaison). Comparaison Python code 0, 33 fichiers identiques aux copies build/M28/A et B, empreinte du schéma de test égale à build/M28/test.json. Pas de régénération locale ni de nouvelle comparaison du schéma de production. Aucune réouverture de ces causes.

## Diagnostics et commandes

Toutes les lignes concernent la révision et l’état local ci-dessus. Racine sauf indication. [Journaux audit2006](../../../../../build/validation/), [XML Java](../../../../../build/test-results/test/), [Checkstyle](../../../../../build/reports/checkstyle/).

| Outil et périmètre | Commande ou méthode | Sortie | Erreurs / avertissements | Résultat |
|---|---|---|---|---|
| Gradle 9.9.4 Corretto 21.0.8 Checkstyle 10.26.1 | .\gradlew.bat compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all | 1 cache refusé puis 0 hors bac | 0 / 0 | à jour, XML 38 + 15 fichiers |
| Node 24.22.1 npm 11.19.1 TS 5.9.3 ESLint 10.17.0 | web, npm.cmd run check et npm.cmd run lint | 0 chacun | 0 / 0 | seuil zéro |
| IntelliJ IDEA 2026.3, Project Default attendu | get_project_modules et get_file_problems errorsOnly=false, 121 chemins concordants | RPC sans code shell | 19 / 149 + 113 faibles | [Détail](../../../../../build/validation/audit2006-ide.json), profil et fin d’indexation non attestés, B18 |
| Gradle ciblé | .\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest' | 0 | 0 / notifications JVM | 42 + 17 en 35 s, audit2006-target.log |
| Gradle complet avec Vite 7.3.8 | .\gradlew.bat build | 0 | 0 / notifications JVM | 71 sur 10 XML en 34 s, aucune omission, packaging à jour, audit2006-build.log |
| Vitest 4.1.12 | npm.cmd --prefix web test | 0 | 0 / 0 | 39 sur 6 fichiers en 6,51 s, audit2006-vitest.log |
| Python 3.13.7 | python -B -m unittest discover -s DOSSIER dans tools, .agents/skills/story-loop-fr/scripts et story-docs/scripts sous .agents/skills et ia/skills | 0 chacun après reprise WinError 5 sur temporaires | 0 / 0 | 3 + 12 + 4 + 4 |
| Docker Compose et Chromium | powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0 | 0 / 1 npm | 29 en 22,5 s, reconstruction Quarkus, nettoyage confirmé, audit2006-ui.log:114 |
| Git, client généré | git diff --check 494158bb | 2 | espaces finaux dans 14 fichiers | B10, vérifier le générateur |

CDS et chargement dynamique Byte Buddy concernent la JVM de test. Vérifier la compatibilité de l’agent Mockito avant changement de JDK. npm ci dans Docker signale 0 vulnérabilité sur 454 paquets, sans garantie exhaustive. La dépréciation transitive du verrou reste bloquante.

## Parcours Chromium

[Rapport](../../../../../build/validation/iac-ui-52ab2bd90bc2/html/index.html), [résultats](../../../../../build/validation/iac-ui-52ab2bd90bc2/results.json) et [29 traces](../../../../../build/validation/iac-ui-52ab2bd90bc2/artifacts/). Une exécution en conteneurs, aucune omission, instabilité ou référence mise à jour. Toutes les lignes sont vérifiées sans anomalie observée.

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

## Avis et mandats

[Registre](missions.json) contrôlé par python tools/workflow.py --missions avant les vagues. Agents qa_ du registre, modèle et coûts non exposés, heures de Paris approximatives, mandats de 10 minutes chacun. Aucun fichier produit touché. Reçus par vague, limites et résultats détaillés ci-dessus.

- 20 h 06–07, perimetre et metier, Git et lecture story et tâches, 20–30 s.
- 20 h 07–09, regression, architecture, robustesse, securite, performance, navigation et accessibilite, revue statique et préparation par rg et PowerShell, 10–40 s chacun. Aucun blocage de conception démontré.
- 20 h 09, couverture, matrice et oracles, 20 s.
- 20 h 09–15, statique 45 s, execution environ 4 min 20, nonfunctional 30 s, reprise navigation et accessibilite environ 30 s chacun. Sorties de build uniquement. Le coordinateur a effectué les inspections IDE et les tests Python. Accès hors bac pour caches, temporaires et conteneurs jetables.
- 20 h 15–16, trace 20 s confirme les six critères et les blocages qualité. governance 10 s ne relève aucun dépassement, isolation effective non attestée. Synthèse indépendante sur journaux et grille. Aucune correction, publication externe ou opération Git en écriture.

qa_synthese (10 s) recommande NO GO, confirmé par le coordinateur. Vérifier la DTD et le profil avant toute attribution au produit. La décision appartient à l’équipe.

## Fiches ouvertes

- Cause stable : ide.profile.coverage
- Cause stable : ide.checkstyle.dtd
- Cause stable : workflow.python.inspections
- Cause stable : api.generated.inspections
- Cause stable : web.typescript.inspections
- Cause stable : gradle.tasks.description
- Cause stable : ide.persistence.resolution
- Cause stable : java.tests.inspections
- Cause stable : java.main.inspections
- Cause stable : web.dependencies.encoding
- Cause stable : ide.http.headers

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester la couverture du profil IntelliJ |
| [B08](B08.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Rétablir la résolution de la DTD Checkstyle |
| [B09](B09.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier les diagnostics Python du workflow |
| [B10](B10.md) | P1 | à confirmer | fix_contrat | [B18](B18.md) | Produire un client TypeScript sans diagnostic |
| [B11](B11.md) | P1 | à confirmer | fix_interface | [B18](B18.md) | Traiter les avertissements des composants et tests web |
| [B12](B12.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Décrire les tâches de construction web |
| [B13](B13.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Vérifier la résolution Quarkus et PostgreSQL dans IntelliJ |
| [B14](B14.md) | P1 | à confirmer | fix_backend | [B18](B18.md) | Lever les alertes dans les assertions Java |
| [B15](B15.md) | P1 | à confirmer | fix_backend | [B18](B18.md) | Vérifier les diagnostics Java des services et entités |
| [B16](B16.md) | P1 | à corriger | fix_outillage | Aucune | Éliminer la dépréciation de whatwg-encoding |
| [B17](B17.md) | P1 | à confirmer | fix_outillage | [B18](B18.md) | Faire reconnaître les en-têtes HTTP du contrat |

## Plan de reprise

qa_planification, 20 h 16–18, environ 90 s. Onze créations, aucun réemploi et aucune exécution. B18 → 040, B08 → 041, B09 → 042, B10 → 043, B11 → 044, B12 → 045, B13 → 046, B14 → 047, B15 → 048, B16 → 049, B17 → 050. Exemples HTTP de 043 et 050 relus, non exécutés. 040 en premier, 049 indépendante. 041–048 et 050 attendent la preuve de 040. Un seul auteur à la fois.

Contrôle strict de conversion et cycle.py plan 001 réussis. Relecture des affectations et liens, aucun changement Git extérieur aux treize fichiers de validation et treize fichiers de planification. Réexaminer les preuves après chaque modification avant nouvelle décision.

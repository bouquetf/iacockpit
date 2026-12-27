# Story 033 — validation locale — GO

Les trois critères sont couverts sur le candidat local. Aucun défaut bloquant ou contrôle obligatoire en attente. L’intégration et la qualification de livraison restent du ressort du coordinateur.

## Périmètre et gouvernance

Audit complet local du 27 décembre 2026 dans `.`, branche story/033. Base commune et HEAD 7fba4269527ac24a3320c2a5803f69e3cb930b2f, aucun commit intermédiaire, index Git vide. État de départ et diff dans build/033-status-audit.log et build/033-diff-audit.log, nouveaux fichiers inclus dans le contrôle de contenu. Première édition, cycle 001, tâche 001 terminée. Aucun autre cycle ni correction.

La [story](../../story.md), la [tâche](../../story/task-001-done.md), le [plan](../../cycles/001/plan.json), la [conception](../../conception.md), la [stratégie](../../qualite.md), le [protocole](../../non-fonctionnel.md), la [spécification](../../../../specification/specification.md) et les [exigences](../../../../specification/exigences-non-fonctionnelles.md) fixent les attentes. La [référence fonctionnelle](../../../../reference/specification-cockpit-local.md) éclaire le partage de l’action. Aucun changement de fonctionnalité demandé.

**Avis de gouvernance.** Mission story_validation en contexte neuf distinct de l’auteur, début vers 13 h 29 CET, plafond 20 min. [Registre du cycle](../../cycles/001/missions.json) et [préparation](../../preparation/recu.md). Le coordinateur confirme l’inclusion avant lancement de a1 des trois chemins supplémentaires infrastructure, ci/evidence.py et ci/test_build.py, nécessaires au graphe et à la classification des échecs. Le prompt archivé est plus étroit. Relecture r1 et contrôle i1 déclarés par le coordinateur. Aucun dépassement du registre constaté. Quatre places occupées, passes locales distinctes selon les profils de périmètre et métier, régression, architecture, robustesse, sécurité, performance, navigation et accessibilité, couverture, statique, exécution et non-fonctionnel, traçabilité, gouvernance, synthèse et planification. Aucune indépendance supplémentaire entre ces passes. Modèle exact et coûts non mesurés. Écritures limitées aux preuves et rapports locaux, sorties de build et éventuels prompts. Aucune publication ou mutation Git.

## Carte et revue de conception

Les 26 classes retirées de src/main/java correspondent exactement, hors fins de ligne, aux 13 classes par module sous legacy-actions et infrastructure. Deux descripteurs beans.xml, assemblage Gradle, diagnostics CI, tests Java et Playwright complètent le diff. Aucun changement de migration, client, interface de production ou source étrangère constaté. Nouveaux identifiants, diagnostics, commentaires et tests en anglais.

- **S et O** — ActionResource expose les routes, ActionService porte les transactions et ActionRepository les lectures. Le module historique se branche par assemblage, sans extension des règles métier dans foundation.
- **L, I et D** — ProjectService implémente le seul port ProjectReferences.requireAccessible(UUID), utilisé par ActionService. GatewayBoundaryTest vérifie le contrat et le sens des références. Le service reste couplé à SecurityGateway et à la lecture SQL de projects.owner_id. Préserver ce schéma tant que la formule existe.
- **DRY** — conservation de la passerelle, de l’audit et du rejeu en un seul exemplaire. Les deux marqueurs de ci/evidence.py reflètent les diagnostics de verifyModules. Les tests les exercent séparément.
- **KISS et YAGNI** — déplacement sans adaptation métier, nouveau stockage ni synchronisation. Deux modules suffisent ici. Coordonner avec #032 pour éviter deux versions d’infrastructure et vérifier la configuration de confiance de ci/promotion.py lors de l’intégration du nouveau verifyModules.

## Matrice finale de traçabilité

Toutes les lignes concernent la tâche 001. Les références aux journaux 033-* sont relatives à build/. Les contrôles UI sont détaillés plus bas.

| Critère et exigences | Attendu, risque | Observation et preuve |
|---|---|---|
| C1 · NFR-Q-006, NFR-Q-007, NFR-S-007 | Contrat minimal, aucun retour du noyau vers Action ni accès direct | Revue ci-dessus, build.gradle.kts lignes 101–164, verifyModules et 4 GatewayBoundaryTest verts. Sondes hors ligne avec `gradlew.bat verifyModules --offline -I build/033-probe.gradle -PauditProbe=cycle` puis dependency, codes 1 attendus pour cycle infrastructure ↔ legacy-actions et lien legacy-actions → gateway. 033-cycle.log et 033-dependency.log. |
| C2 · NFR-Q-009 | États et contrat inchangés | ActionStateTest vérifie les quatre noms et transitions. 033-contract-final.log et verify_modules.py --self-test confirment OpenAPI et 9 ressources, détection de retrait CSS volontaire. 033-restart.log initial a échoué sur la comparaison binaire Windows. 033-retest.log et comparaison indépendante des 35 fichiers de client033-WJElQf/generated aux blobs Git identiques après normalisation CRLF/LF. Aucun correctif dans cet audit. |
| C2–C3 · NFR-S-001, NFR-S-003, NFR-S-004 | Refus après révocation sans fuite ni second effet | ActionResourceTest.java:810, création SQL historique à révision 17, sauvegarde 18 avec échéance conservée, rejeu identique, deux listes concordantes. Refus 403 sur projet, liste, rejeu et nouvelle modification, une seule entrée UPDATE. |
| C2 · NFR-S-002, NFR-S-006 | Aucune valeur sensible dans les preuves, isolation | Tests scheduleLimits et auditOnlyCommittedActionChanges sur détails filtrés, ci.test_build.ModuleReportTests vérifie l’absence de SYNTHETIC_MARKER après échec. Données fictives, PostgreSQL jetable, navigateur sans port hôte. Ne pas publier les traces brutes. |
| C3 · NFR-R-001, NFR-R-002, NFR-R-005 | Mise à niveau et redémarrage sans perte ni doublon | [Inventaire](../../inventaire.md), 033-retest.log, restart033.py et instantanés de l’auteur revus. Égalité JSON des sept tables entre 033-before et upgraded puis edited et replayed. Deux projets, une action, une planification et un lien. Révision 1 → 2, journal, clés et événements de 4 à 5 chacun. Rejeu après redémarrage de l’application sur base PostgreSQL 17 conservée, sans deuxième copie. |
| C2–C3 · NFR-R-003, NFR-R-004 | Conflit et panne sans écrasement | concurrentPatchesCommitOnlyOneUpdate, outageOnlyOnProjectReferenceHidesActionAndRejectsWrite, retryAfterLostPatchResponseCommitsOneRevisionAndOneAuditEntry et parcours de reprise. |
| C1–C3 · NFR-Q-001 | Aucun nouvel échec de compilation, typage ou lint | Comparaison des quatre outils ci-dessous. |

**Mesures exploratoires.** projectActionReadsStayBounded couvre les lectures groupées à 1, 10 et 100 liens. Dans 033-retest.log, lecture après redémarrage en 511,63 ms et 310,29 Mio puis 49,15 / 30,85 / 42,30 ms et 310,63 à 311,29 Mio. Aucun seuil de charge ni comparaison statistique. Surveiller latence, conflits et nombre de requêtes après composition avec workspace.

## Diagnostics et commandes

Politique errors-v1 du cycle. Empreinte de référence 636881202dca2e56c6a97dae4642e40a1d65dece8972aa595e619665c306fcaa et candidat local 2d75a896e4533a2b03227ff58d616301c8bfdefd8f718f5ca970cc4791a2e604 avant production du dossier, stables avant et après collecte. Base exportée dans build/033-ref. Windows 11, Python 3.13.7, Gradle 9.9.4, lanceur et daemon Temurin 25.0.5.1. Les chemins 033-ref-* et 033-candidate-* fournissent journaux et JSON par outil.

| Outil et profil | Périmètre et commande | Codes base / candidat | Erreurs / avertissements par côté | Statut |
|---|---|---|---|---|
| javac 25.0.5.1, release 25, -Xlint:all | Tous modules, main et test, commande Gradle G | 0 / 0 | 0 / 0 | réussi |
| Checkstyle 10.26.1, config/checkstyle/checkstyle.xml | G, 68 fichiers de chaque côté, 4 puis 6 XML | 0 / 0 | 0 / 0 | réussi |
| TypeScript 5.9.3, tsconfig.json | web, src et tests, npm.cmd run check | 0 / 0 | 0 / 0 | réussi |
| ESLint 10.17.0, eslint.config.js | web selon profil, npm.cmd run lint | 0 / 0 | 0 / 0 | réussi |
| IntelliJ | Facultatif, aucun export attesté sur ce worktree | inconnu | inconnu, alertes faibles comprises | non mesuré |

G depuis chaque racine avec `.\gradlew.bat compileJava compileTestJava checkstyleMain checkstyleTest verifyModules --max-workers=2 --continue --warning-mode all --rerun-tasks`, npm ci puis buildWeb inclus. Le premier accès sandbox au verrou du wrapper était refusé, collecte autorisée ensuite. Comparaison par `python -B tools/validation_summary.py --target 7fba426 --policy errors-v1` avec quatre paires --reports (build/033-compare.py et 033-summary.json), code 0, pass, 4 appels, 0 en attente, aucun diagnostic dans les cinq classes pour ces outils. Hors de ces quatre analyseurs, six avertissements Gradle Kotlin sur les propriétés déléguées des deux nouveaux modules, lignes 6 à 8, confirmés au build Docker. Trois messages de dépréciation locaux dédupliqués. Quarkus signale les packages partagés gateway, action et audit. Notifications externes d’accès natif Gradle et de partage de classes JVM. Ces avis ne bloquent pas sous errors-v1.

- `python -B -m unittest ci.test_build.ModuleReportTests`, code 0, 3 cas. Aucune modification du planificateur Jenkins ou de la promotion. NFR-C hors qualification locale de l’application, contrôle du mécanisme de diagnostic couvert. Aucun appel à Jenkins.
- Preuve ciblée 033-rerun.log, 49 cas ActionResourceTest. `.\gradlew.bat build --max-workers=2 --continue`, code 0, 033-build.log, 4 tâches exécutées et 30 à jour dont test et quarkusBuild. Réutilisation de 033-all.log et 033-pack-final.log, 17 suites XML relues, 142 tests, aucun échec, erreur ou ignoré. Pas de tests autonomes dans les sous-modules, couverture par le serveur.
- Dans web, `npm.cmd test`, code 0, Vitest 4.1.12, 9 fichiers et 80 tests verts, 033-vitest.log.


## Parcours et contrôles non fonctionnels

C2–C3, tâche 001, Chromium via Playwright 1.66.1, suite isolée exécutée une fois par `powershell.exe -NoProfile -File build/033-ui/validate-ui.ps1`, code 0. Copie du script web avec seule surcharge Compose build/network.yaml, sous-réseau libre 10.232.33.0/28. PostgreSQL temporaire et image de test Quarkus. Réseau, volume et conteneurs dédiés retirés par le script. Références visuelles préservées. Preuves dans build/033-ui.log et build/validation/iac-ui-641fa00215a4/ (results.json, html/index.html, 45 traces). 45 réussites en 32,9 s, aucun ignoré, instable ou échoué.

| Exigences | Parcours, entrée, attendu | Observé et preuve | Résultat |
|---|---|---|---|
| NFR-A-001, NFR-A-002, NFR-A-003, NFR-E-001, NFR-E-007 | Bureau 1280 × 720, choisir le secondaire, éditer au clavier, sauvegarder et recharger | Cas 17, ui.test.ts:229 et artifacts/ui-one-shared-action-keeps-b51ee--a-keyboard-edit-and-replay-chromium/trace.zip. Entrée par boutons nommés, focus Edit Action, Action Title renseigné, PATCH réel et rejeu même ETag et corps, deux listes avec un seul UUID et échéance intacte. Cas 18–21 via Tab et accès direct, cas 43–45 au clavier et au pointeur. | Vérifié, aucun écart |
| NFR-A-004, NFR-E-005, NFR-E-006 | Refus explicite avec saisie conservée, attente et double envoi empêché | Cas 26 à 320 px, liaison refusée simulée puis acceptée, focus et brouillon conservés. Cas 33 sur ordinateur, 403 retardé, alerte textuelle, un seul POST malgré Entrée répétée. action-form.test.tsx:137 vérifie Saving... désactivé jusqu’au succès. Cas 27 sur réponse PATCH perdue. | Vérifié, aucun écart |
| NFR-A-005, NFR-A-011 | Contraste normal ≥ 4,5 et aucune violation ajoutée | Cas 16, Edit Project au survol et focus à 320 px, seuil mesuré et atteint. Sept pièces axe relues, deux listes vides simulées 320 et 1440, détails, action partagée, liaison, refus et succès. Zéro violation, zéro règle incomplète. Captures vides à 390 et 768 également réussies. | Vérifié sur états testés, aucun écart |

Zoom 200 %, lecteur d’écran, autres moteurs et inspection IDE hors preuves obligatoires. Aucun certificat WCAG. Pas d’essai de charge, de déploiement #028, de vérification distante des dépendances ou de promotion. Revoir avant composition avec #032 le partage de package, la migration future des propriétés Gradle et la compatibilité des contrôles de confiance. Ces points de suivi ne constituent pas une anomalie démontrée.

**Avis de traçabilité et synthèse.** NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 et NFR-W-005 appliqués par les liens, exclusions et oracles ci-dessus, sans nouveau seuil. NFR-W-007 et NFR-W-008 couverts par la séquence ciblée puis générale et la réutilisation des preuves à contenu constant. NFR-W-009, aucun défaut antérieur hors périmètre démontré à inscrire. Après collecte, l’empreinte e1a3a4595e46b859aa8616e78b1847b43e628095e4a963196f30a04cee0869ca diffère uniquement par l’ajout de la mission qa_governance. Recalcul en mémoire sans cette entrée conforme à l’empreinte testée, avant rédaction du présent rapport. Le contrôle indépendant qa_governance confirme les registres et la couverture du diff, sans violation constatée. Horodatage de l’extension et durées effectives des autres missions non attestés indépendamment. `python -B tools/workflow.py --missions docs/stories/033/cycles/001/missions.json` et `git diff --check` réussis. Durée de la mission de validation environ neuf minutes.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucun constat à convertir. Aucune tâche créée ou réutilisée, aucune dépendance nouvelle. La tâche 001 terminée est conservée. Pas de correction à lancer.

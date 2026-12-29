# Story 070, validation UI du cycle 002 — NO GO

Le 28 décembre 2026, audit complet sans correction de la [story 070](../../story.md). Racine .worktrees/070, branche story/070. Base explicite, ancêtre commun et HEAD 9a7b13e6b45c4e80c31c3ef6788a1855d1164934. Index Git vide. 24 fichiers suivis modifiés, 1 609 ajouts et 337 retraits. 48 non suivis au relevé initial, dont le registre de cet audit, ci/sync.py, ci/test_sync.py et ci/test_qualification.py. Le reste documente la story. Aucun fichier produit étranger détecté. Aucun changement de web ou src.

La déduplication interdit la revalidation d'une paire redevenue courante. L'autorisation après attente d'un agent reste à démontrer. La suite obligatoire échoue sur le transfert de focus à 320 px et la mesure concurrente reste incomplète. Les succès de qualification isolée ne lèvent pas ces blocages. Aucune promotion réelle ni fusion autorisée.

- Cause stable : ci.admission.recurrent-pair
- Cause stable : ci.admission.waiting-ticket
- Cause stable : ui.link.alert-focus
- Cause stable : ci.qualification.incomplete

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B08](B08.md) | P1 | à corriger | story_realisation | Aucune fiche | Réadmettre une paire redevenue courante |
| [B09](B09.md) | P1 | à confirmer | story_realisation | Aucune fiche | Vérifier le refus après attente d'un exécuteur |
| [B10](B10.md) | P1 | à corriger | fix_accessibilite | Aucune fiche | Fiabiliser le focus de l'alerte après perte de réponse |
| [B06](B06.md) | P1 | contrôle bloqué | story_realisation | [B08](B08.md), [B09](B09.md), [B10](B10.md) | Qualifier les deux jobs et les paquets après résolution |

## Revue de conception

[Reçu des revues](revues.md) et [registre](missions.json). SRP, DIP et KISS, vérification Git coûteuse sous verrou SQLite sur les seules fixtures sans origin, stop peut échouer et doit alors être confirmé séparément. OCP et DRY, liste des étapes dupliquée entre les deux parcours. LSP et ISP, double TEST compatible avec les cinq opérations consommées. YAGNI, aucune abstraction spéculative identifiée. Pas de modification d'interface métier. Conserver les vérifications indépendantes et la séparation entre synchronisation, admission, exécution et promotion.

Hors des corrections obligatoires, suivre le coût de consultation de l'historique Jenkins et la durée du scan et de fsck, les attentes d'agent, les statuts unknown et les fins manquantes. Une référence supprimée suspend tout le scan par conception. Après arrêt confirmé, l'opérateur doit vérifier la liste autorisée. Étudier une migration v5 peuplée pour #071. Vérifier les témoins avant la comparaison de résumés dans les tests pour réduire le risque d'affichage en cas de panne future. Aucune fuite observée. La décision d'intégration appartient à l'équipe.

## Matrice des critères et des exigences

Les chemins de journaux ci-dessous partent de build/070/c2. Critères selon la [story](../../story.md), les [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md#infrastructure-cicd) et la [spécification CI/CD](../../../../specification/ci-cd-locale.md). Tâches 001 à 003 clôturées, 004 ouverte. Les preuves de l'incrément ne certifient pas les autres incréments.

| Critère et tâches | Attendu | Observation et preuve |
|---|---|---|
| C1, 002 et 004 | Deux jobs de confiance réappliqués, témoin ignoré | Vérifié. iacockpit-branches et iacockpit-master, test_cluster.py:230-278,518,569 et 004bbuild.log. |
| C2, 001, 002 et 004 | Synchroniser les refs autorisées, refuser avant attribution | Origine, SHA, rôle et révocation avant sortie de verrou contrôlés, test_sync.py:134-166 et test_cluster.py:587-624. Contrôle après attente d'un agent non démontré, B09. |
| C3, 002 à 004 | Dédupliquer, revalider au changement et invalider l'accord, limiter les exécutions | Accusé perdu, redémarrage, cible seule et relance vérifiés, test_cluster.py:548-585,626-640. Retour de paire en échec, B08. Mesure complète bloquée, B06. |
| C4, 002 et 004 | Étapes et motifs visibles, plan complet sur paquet | Graphe, test rouge, conflit et sonde dans test_qualification.py:236-289,365-379 et 004bqual-verified.json. Qualification concurrente en échec, B10 et B06. |
| C5, 003 et 004 | Preuves reliées, refus en défaut, TEST saine conservée | 5 manifestes et 3 paquets rapprochés. Refus et santé dans test_qualification.py:331-345,455-459 et 004bqual.log. Approbation simulée. La paire redevenue courante reste à traiter en C3. |
| C6, 003 et 004 | Valider le nouveau SHA master et son propre paquet | Squash c244de67 distinct de b808832f, reçu de branche refusé, test_qualification.py:445-455. Même chemin par pointe intégrée après rebase, rebase non simulé séparément. Aucune fusion ou installation personnelle. |
| NFR-C-002 et NFR-C-003, C1-C3, 002 et 004 | Un actif par branche, deux au total | 004btarget.log:85 et 004bbuild.log:537, 4 intervalles d'admission conformes. 004bconcurrency.log:110-172, deux simultanés, troisième après libération. Fin du rouge manquante, mesure de lot incomplète B06, aucun dépassement établi. |
| NFR-C-006 et NFR-C-007, C2-C6, 001 à 004 | Rattachement des preuves et refus des preuves incomplètes | Manifestes, SHA et paquets rapprochés, omission et substitution refusées, test_qualification.py:331-345. Diagnostic du paquet rouge expurgé, qualification refusée. Fraîcheur aux changements successifs et après attente à compléter en B08 et B09. |
| NFR-C-008, C4-C5, 002 à 004 | Diagnostic hors ligne expurgé et durable | 5 archives relues à 80 et 120 colonnes après nettoyage, aucun témoin relevé, 004bqual.log:238-244 et test_qualification.py:462-481. Trace UI brute non conservée selon profil. |
| NFR-C-010 et NFR-C-011, C1-C6, 001 à 004 | Séparation et nettoyage complet | 004bconcurrency.log:121, accès croisés 0. 004bqual.log:239, inventaire jetable vide. 27 éléments antérieurs, initial004.txt et after004b.txt identiques. |

Recommandations C1, C4, C5 et C9. Sur trois tentatives, maximum observé de 2,086 s de détection pour 60 s visées, cumul maximal des étapes 347,510 s pour 1 800 s visées. Runner à 3,95 CPU, 2,66 Gio et 881 556 Kio temporaires au plus sur échantillons, repères 4 CPU, 8 et 10 Gio. Pics intermédiaires inconnus. Sorties à deux largeurs vérifiées. C12 et C13 exclus par le référentiel. Pas de nouvelle API, migration PostgreSQL ou interface produit dans ce diff.

## Exécutions retenues et rapprochement historique

Racine du worktree. Preuves sous build/070/c2 et [reçu 004](../../cycles/002/task-004.md). Réservation r724b/reservation.json en révision 19 pour 1a3ff2d501b5804302a94ce361f825cd3a99e74006380338f4010bf8ea1efbb5. Images TRUST d8a2fb28 pour la suite historique, HEAD 1ed85e7e pour la qualification, navigateur 67a8cf2e. Python 3.13.7, Docker 29.9.2, JDK 25.0.5.1. Runners isolés et origines Git synthétiques, adresses locales adaptées. Concordance des 58 entrées application et 29 qualité du manifeste avec le worktree. Après les reçus, révision 20 c458ea89, seul le suivi change. Pas de nouvelle exécution complète, aucune addition de suites. Cache Gradle non attesté indépendamment.

| Commande depuis la racine | Code et observation |
|---|---|
| `python -B build/070/c2/check.py r724b fast ci.test_build.QualificationStartTests ci.test_build.QualificationSamplingTests ci.test_broker.QualificationBatchTests` | 0, 61 tests en 42,279 s, r724b.log. |
| `python -B -m unittest ci.test_cluster.ClusterTests.test_synchronized_roles_and_lost_acknowledgement ci.test_qualification.QualificationFixtureTests.test_guide_commands_on_a_branch_and_its_squash` | 0, 2 tests en 57,939 s, 004btarget.log. |
| `python -B -m unittest ci.test_cluster ci.test_build` | 0, 26 tests en 3 186,184 s, 004bbuild.log. |
| `python -B -m unittest ci.test_qualification` | 0, 6 tests en 1 240,706 s, 004bqual.log. |
| `python -B build/070/c2/archive_check.py 004bqual` | 0, 004bqual-verified.json. Lecture indépendante des cinq manifestes et trois tar par Get-FileHash, concordance. |
| `python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --concurrency` avec SHA complet du HEAD | 1, 004bconcurrency.log, échec UI sur le troisième paquet, fin incomplète. |
| `python -B build/070/c2/focus.py` | 1, focus-observations.json, 1 échec sur 24, paquet distinct. |

Dans [l'édition précédente](../2026-12-28-1628-9a7b13e/index.md), les constats sont rapprochés ainsi.

- B01 et B02, [002](../../cycles/002/task-002.md). À l'incrément f1108687, 56/56 et 83/83. Relance mesurée sur le contrôleur en 15 086 ms, bornes 15 000 incluse et 25 000 exclue vérifiées. Motifs différenciés. Après évolution du Jenkinsfile, nouveau contrôle à 15 087 ms dans 003.log, 162 tests de l'incrément 003. Jenkinsfile, broker.py et test_ci.py inchangés depuis. Le contrôle final de cluster confirme les motifs et le graphe (test_cluster.py:291). Le repli générique pour rapport dépassant 64 Kio reste une limite de console.
- B03, B04, B05 et M01, [003](../../cycles/002/task-003.md). À l'incrément ba641df7, 12 décisions et 162 tests verts. Cible vide de master, vérification des pointes à la décision, reçu obligatoire contrôlé et substitution refusée. M01 infirmé en simulation, reprise unique du nettoyage après panne, test_deployment.py:462. Code des décisions inchangé depuis 003, cluster et paquets revérifiés dans 004. B08 porte sur le retour d'une paire historique, distinct de la vérification d'une pointe entre deux scans.
- B07, guides mis à jour, commandes et réconciliation contrôlées dans 004btarget.log et 004bqual.log. Aucun nouveau travail de documentation sur ce constat. B06 reste ouvert malgré les preuves nouvelles, le test concurrent est obligatoire. L'absence de simultanéité initiale est levée sur la reprise. Ne pas relancer cette reprise consommée.

## Contrôles et diagnostics

Politique errors-v1 du [plan figé](../../cycles/002/plan.json). Revue de conception Q6 et grille statique documentées dans le [reçu](revues.md). Les diagnostics obligatoires du diff concernent la CI et ses scripts. Le profil de contrôle du paquet est inchangé. Les 87 fichiers Java, 59 TypeScript et 41 ESLint couverts selon tools/diagnostics.py:76-91 sont identiques après normalisation des fins de ligne. Ni le plan ni le diff ne désignent de nouvelle paire de rapports applicatifs pour cette modification CI. Pas de comparaison globale certifiée des quatre outils, ni de classement de leurs avertissements. La revue simulée de ci/test_qualification.py:310-311 n'apporte aucune preuve de ce type. Obtenir les rapports indépendants requis pour une promotion réelle, avec `--policy errors-v1`. Une modification web ultérieure imposera une nouvelle comparaison ciblée.

| Outil, révision et méthode | Résultat et limites |
|---|---|
| Python 3.13.7, json et PyYAML 6.0.3, `python -B -` à la racine, compilation en mémoire et lecture JSON et YAML sur le diff CI | Base 16 Python, 2 JSON et 1 YAML. Worktree 19 Python, 2 JSON et 1 YAML. Code 0 des deux côtés, zéro erreur ou avertissement. Code, commentaires et tests en anglais. |
| Git, `git diff --check HEAD` et diagnostics.py avec `--snapshot --target 9a7b13e6 --policy errors-v1` | Codes 0. Le cliché global varie avec les reçus. Référence 81d8defa9471cb3c9f968bbdc81d4fba9bc940da0f591536d302680912eb381a. |
| Jenkins, Groovy et pipeline, r724b | Deux jobs appliqués, tests réels de cluster et graphe. Absence d'erreur de compilation observée, avertissements inconnus. |
| Gradle 9.9.4 JDK 25 Checkstyle 10.26.1, Node 22.20.0 npm 10.9.3 TypeScript et ESLint des paquets, ci/runner/step.sh quick | compileJava, compileTestJava, checkstyleMain, checkstyleTest, verifyModules, npm check et lint, code 0 sur chacun des trois PASS. Aucune erreur rapportée. Une occurrence staticWarnings par quick, répartition et gravité inconnues. Java signale la JVM une fois et contract le générateur une fois par paquet. Avis de l'environnement séparés, sans diagnostic imputable établi. |
| JetBrains, SDK configuré Temurin 25 | Lecture de ci/sync.py sans diagnostic retourné. Profil, plugins et indexation non attestés. Couverture partielle et compteurs globaux inconnus y compris faibles. Facultatif Q4 et Q5. |

Q7, frontières contrôlées dans quick et contract, sans changement de module produit. Q9, reproductions avant et après dans les reçus 002 à 004. Les futurs correctifs nécessitent leur propre test. Q2 et Q3 indicatifs, aucun seuil de couverture Q8 ajouté.


## Parcours UI du paquet

Chromium Playwright 1.66.1, axe 4.14.1, profil ci/runner/browser.py. Les trois PASS de 004bqual-verified.json (bbad924b, c2f4093f et 0e011fff) portent chacun 48 identités distinctes réussies, 3 accessibilité, 27 UI, 10 workflow et 8 release. Pour la concurrence, 004bconcurrency.log rapporte 48/48 sur a585b2f3 et b9a167e4 puis 47/48 sur a0512622. Pour chacun des six, 15 audits axe, 0 incomplet, 0 violation et aucune trace signalée manquante. Les empreintes et tailles sont disponibles, pas les traces brutes.

| Écran, état, saisie | Action, attendu et observé | Statut |
|---|---|---|
| Projets et actions sur paquets PASS, pointeur et clavier | Refuser puis accepter le passage Alpha vers Beta en cours d'édition, annuler, sauvegarder et recharger. Brouillon protégé, données isolées et persistantes après resélection. workflow.test.ts:298-449. | Vérifié. La restauration automatique de la sélection n'est pas établie. |
| Liste et édition, écrans de test 320, 390, 1280 et 640 px échelle 2 selon scénario | Responsive et focus ciblé, contraste Edit Project au moins 4,5:1. À 1440 px, distinguer la liste vide simulée et les identifiants longs du stockage réel. | Vérifié aux dimensions des assertions. |
| Edit Review, 320 × 800, clavier, perte de réponse | Link to another project, sélection par flèches, Tab, Entrée sur Confirm Link. Focus attendu sur alerte. Échec sur a0512622, ui.test.ts:687-741 ligne 721. Contrôle du premier 204, cible conservée et reprise identique avec une seule révision après actualisation placés après l'arrêt. Vérifiés sur les PASS seulement. | Échec P1, B10. Qualification bloquée B06. |
| Diagnostic distinct sur 0e011fff, même scénario | focus.py et focus-observations.json, code 1. Alerte présente avec focus sur un bouton non identifié au 4e essai, 23 autres alertes focalisées. | Intermittence reproduite, cause technique indéterminée. |

La cible est arrêtée. Aucune nouvelle session ni reconstruction. Pas de preuve de tabulation intégrale depuis le chargement, de non-masquage à toutes largeurs, de 412 px, de zoom natif, de double clic ni d'annonce vocale. Essais exploratoires hors des obligations de cette story CI. Aucune certification WCAG. Le blocage repose sur la suite exigée par la tâche 004, pas sur une inférence de violation WCAG.

## Vague 6, avis indépendants

v76t qa_trace, 21 h 04 à 21 h 06. NO GO. Vérification des tâches et NFR dans la matrice, 58+29 empreintes conformes. C1 et C6 étayés, C5 sous réserve de fraîcheur. C2 à C4 bloqués. NFR-C-002 et 003 partiels, 006 et 007 incomplets, 008, 010 et 011 étayés. Une seule édition antérieure. B01 à B05 et B07 résolus sur les scénarios vérifiés, M01 infirmé en simulation. Mesure B01 de 003 rapprochée après relecture. B06 reste ouvert. B08 à B10 distincts.

v76g qa_governance, 21 h 04 à 21 h 05. Registres vérifiés par tools/workflow.py --missions, codes 0. Cinq diffs des auteurs comparés, aucun débordement constaté. Deux cycles et une reprise par tâche 003 et 004. Contrôle automatique de l'auteur a724 refusé avant exécution pour risque Docker, contrôles ciblés substitués, intégration par le coordinateur du cycle. P3 de suivi, fin a723 à 17 h 05 ou 17 h 06 selon reçu, créneaux r724/i724 à préciser par le responsable du cycle. Pas de dépassement établi. Coûts, exhaustivité des appels externes et isolation effective non vérifiables. Git stable, aucun écart de mandat exécuté établi.

v76s qa_synthese, 21 h 06 à 21 h 08. NO GO confirmé par le coordinateur. C3 en échec, C2 incomplet, C4 en échec. La mesure de lot B06 échoue en conséquence de B10. Aucun dépassement du plafond de deux ni allocation indue établis. Comparaison Q1 appliquée aux scripts CI modifiés. Revue humaine du mécanisme Jenkins et contrôle des preuves indépendantes avant toute promotion réelle. Les deux registres et git diff --check ont été vérifiés avant décision, codes 0.

Précision du coordinateur du cycle après l'avis de gouvernance. Diff a723 figé à 17 h 05, reçu finalisé hors sources jusqu'à 17 h 06. Registre r724/i724 contrôlé à 17 h 43, missions parallèles de 17 h 43 à 17 h 46 environ. Relectures favorables reçues avant le passage en intégration ciblée à 17 h 46 min 41 s. L'écart d'horaire est expliqué.

## Correspondance des tâches

Le contrôle initial a reconnu B06 en 004 et signalé l'absence de ses nouveaux prérequis. La [copie initiale de 004](initial-004.txt) a été conservée avant adaptation, SHA-256 5211816730a4f4a3b7196ebda25e7df0eb582c3bc333a7f8d277bfb77d8dfa60, conforme au plan 002. B07 est un rappel historique. Les tâches closes 001, 002 et 003 sont intactes.

| Constat | Tâche | Décision et dépendances |
|---|---|---|
| B08 | 005 | Créée, disponible pour un futur mandat |
| B09 | 006 | Créée, à caractériser, coordonner les écritures de ci/test_cluster.py avec 005 |
| B10 | 007 | Créée, diagnostic UI et régression |
| B06 | 004 | Réutilisée, après 003, 005, 006 et 007 |

Ordre strict 005, 006, 007, 004. Prochain numéro libre 008. Aucune exécution par la planification. Les deux cycles automatiques et la reprise de 004 sont consommés. Toute nouvelle intervention demande un mandat distinct. Exemple de reprise ciblée après accord uniquement, `$validation-workflow-fr story 070 UI avec corrections fiche docs/stories/070/validation/2026-12-28-2047-9a7b13e/B08.md`.

**Candidat de 004 après 007.** Les scénarios actuels partent de HEAD. Après une modification web locale, HEAD seul ne suffit plus. Avant toute qualification, rapprocher les empreintes des fichiers UI corrigés en 007 et des tests associés avec les octets du candidat synthétique et du profil réellement exécuté. Rattacher le paquet à ce candidat par manifeste. Toute différence non expliquée bloque la qualification. Aucun commit du worktree n'est autorisé.

Le contrôle `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/070/validation/2026-12-28-2047-9a7b13e/index.md --strict` valide les quatre attributions. Code 0 pour ce contrôle, `python -B tools/workflow.py --story 070`, les deux registres et `git diff --check`. Le rappel de cartographie NFR manuelle est traité dans la matrice. Cette validation documentaire ne change pas le verdict produit.

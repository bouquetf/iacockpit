# Story 025 - NO GO

L’observation peut sélectionner un SHA qui n’est plus la pointe. Une réponse de file mal formée peut interrompre l’observateur. L’inspection JetBrains est désormais disponible et signale un avertissement faible.

- Cause stable : ci.source.stale-packed-ref
- Cause stable : ci.client.invalid-queue-item
- Cause stable : ci.quality.read-ref-warning
- Cause stable : ci.timeout.restart-evidence

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B05](B05.md) | P0 | à corriger | story_realisation | - | Observer la bonne pointe pendant un compactage |
| [Q02](Q02.md) | P0 | à corriger | story_realisation | - | Lever le diagnostic dans la même lecture Git |
| [B06](B06.md) | P0 | à corriger | story_realisation | - | Conserver la visibilité et la reprise sur file invalide |
| [Q03](Q03.md) | P0 | contrôle bloqué | story_realisation | - | Distinguer une reprise d’un nouveau délai |
| [Q01](Q01.md) | P1 | contrôle bloqué | fix_outillage | - | Confirmer l’inspection finale sans avertissement |

Conserver 005 inchangée. Le contrôle reste possible dès maintenant. Pour la validation du contenu corrigé, faire passer les P0 en priorité puis réinspecter. Le défaut d’accès de [l’édition précédente](../20261222-2133-8661456/index.md) est levé. Q01 reste ouverte pour la validation globale. Son blocage actuel est celui de Q02, sans cause externe distincte. Les 24 diagnostics du périmètre 010 ont disparu. B05 et B06 visent des cas distincts, sans réouverture de la tâche terminée.

## Périmètre et critères

Story [025](../../story.md) entière sur story/025-ci dans .worktrees/025. Base, merge-base et HEAD 8661456772fb0cf324223c83443c0154e36165ee plus travail local du 22 décembre 2026. Index Git vide. Git diff HEAD et status --short --untracked-files=all au départ, 124 chemins dont 9 documents suivis modifiés (guides, spécifications, plan et stories 025 à 029), 90 nouveaux documents dont ADR 002 et pièces du workflow, 21 fichiers ci/ non suivis à inclure explicitement. Les quatre écarts .idea restent étrangers (db-forest-config.xml absent, vcs.xml, inspectionProfiles/Project_Default.xml et .name). Notification de conversion CRLF sur le profil local hors cible.

[Décision Jenkins](../../../../architecture/adr-002-jenkins-local.md), [qualité](../../cycles/005/qualite.md) et [protocole CI-1](../../cycles/005/non-fonctionnel.md). UI non applicable, CLI et Jenkins standard sans personnalisation. Aucun contrat applicatif, composant Java ou web affecté. Gradle, Checkstyle, npm, client généré, Playwright et axe non applicables. L’objet livré est l’infrastructure de métadonnées. Le checkout et le build du candidat relèvent de 026.

| Critère | Risque, action et oracle | Résultat et preuves |
|---|---|---|
| C1 | Lancer puis recréer Compose, attendre isolation, persistance, 0 + 1 + 1 exécuteurs, boucle locale | Conforme sur pile jetable. ci/test_cluster.py:98-184 vérifie graphes, droits et historique. |
| C2 | Deux scans de la même pointe doivent produire une seule admission pour son SHA. Refus avant agent si invalide | Échec B05 lors du compactage malgré la déduplication SQLite de ci/registry.py:29-30. Cas statiques et concurrence couverts par ci/test_ci.py:43-117 et ci/test_cluster.py:185-193. |
| C3 | Recréer avec file, perdre la réponse, réconcilier sans doublon, conserver l’historique puis relancer avec filiation | Identité de file et retry vérifiés dans ci/test_cluster.py:179-184 et ci/test_ci.py:145-229,328-367. Échec B06 sur objet imbriqué invalide. Fin du job précis resté en file non vérifiée. |
| C4 | Publier des paires et interrompre agent puis contrôleur, vérifier seuils et délai cumulé | Mesure nominale conforme, preuve de reprise partielle Q03. ci/test_ci.py:328-401 vérifie expirations, un seul démarrage et absence de succès tardif. |
| C5 | Après prise de possession, acquitter stop avant POST. Ne pas exécuter le candidat | Conforme dans la limite M02. ci/registry.py:37-63 et ci/client.py:40-45 sérialisent l’envoi. ci/test_ci.py:43,124-143,201-229,254,300. Pipeline de confiance sans checkout. |

## Conception

Observation, registre et transport distincts. jobs.json étend les routes sans modifier l’adaptateur. Le contrat réduit submit et lookup permet la substitution dans les tests. Registry crée directement Jenkins et lui passe son verrou, couplage acceptable tant que les pannes restent testables. Pas de second ordonnanceur ni d’abstraction anticipée. Le contrôle indépendant des SHA aux deux frontières est justifié. La validation des noms de branches diffère entre ci/source.py:15-19 et ci/jenkins/init.groovy:53-60. Le manifeste livré ne contient pas de branche invalide. Code, commentaires et tests examinés en anglais. Aucun nouveau commit.

## Mesures non fonctionnelles

| Risque et objectif | Méthode et observations | Décision |
|---|---|---|
| CI-1, moins de 60 s, une par branche et deux globalement | Windows, Docker Linux, main et review synthétiques, publication à confirmation. Échauffement 1,991 s puis maxima 1,416 / 1,745 / 1,878 s (deuxième valeur brute 1,745213 s, arrondie à 1,746 dans le reçu). Huit succès. Pic 2 à chaque paire. | Conforme à cette charge selon measure5.log. |
| Budget 1 800 s après validation avant node, hors file préalable | Essais accélérés à 15 s avec agent perdu et à 30 s après redémarrage. Bornes des assertions [15,25[ et [30,39[ secondes. | Suites déclarées vertes. Pas de durée brute du cycle 005 ni d’essai de 30 minutes. Après interruption à 7 s, la borne de 39 s seule ne distingue pas un nouveau délai de 30 s. |
| Ressources, sans seuil | Démarrage 9,136 s, nettoyage 2,400 s. Après échauffement, contrôleur 1,009 Gio à 0,68 % CPU, agents 194,1 et 202 Mio à 0,53 et 0,61 %. | Échantillon ponctuel, acquisition à froid et mémoire Python non isolées. |
| Droits et journaux | Contrôleur dédié, volumes et clés séparés, refus anonymes et administratifs, paramètres rejetés avant agent. Aucun secret apparent dans la mesure. | Pas d’inspection exhaustive des journaux internes ni de vérification externe des dépendances. |

## Contrôles sur le même état

Toutes les commandes partent de la racine du worktree. Les [preuves de 010](../../cycles/005/task-010.md) et [de 005](../../cycles/005/task-005.md) sont réutilisées sur les 21 empreintes concordantes de build/validation/ide5/audit.json. Aucun redémarrage de service durant cet audit. Les compteurs non consignés sont inconnus.

| Outil, version et cible | Méthode | Code | Erreurs et avertissements | Preuve et statut |
|---|---|---|---|---|
| Python 3.13.7, ci/ | python -m compileall -q ci | 0 | 0 erreur, avertissements inconnus | 11 fichiers, succès |
| unittest, même Python | python -m unittest discover -s ci -v | 0 | 23 succès, 0 échec, 0 saut, avertissements inconnus | 109,779 s selon reçu 010, dont tests sur projets jetables. MonitorTest aussi vérifié séparément, 19/19. |
| Docker 29.9.2, Compose v5.6.1 | docker compose -f ci/compose.yaml config -q | 0 | 0 erreur, avertissements inconnus | Configuration vérifiée. Construction du contrôleur et pipeline exercés par la suite et la mesure. |
| Python et Docker, CI-1 | python -B -m ci measure | 0 | 8 succès, avertissements inconnus | build/validation/jenkins-live-inspect/measure5.log |
| PyCharm 2026.3.2, SDK 3.13, Project Default de HEAD | inspect sur copie cycle5b-project indexée à 23 h 01, export cycle5b -v2 | 0 | ci/ 0 erreur, 0 avertissement ordinaire, 1 faible | Échec Q02. build/validation/jenkins-live-inspect/cycle5b/PyUnresolvedReferencesInspection.xml:4-9. |
| Python, sondes locales | python -B - sur métadonnées synthétiques et doubles de transport | 0 | Deux anomalies reproduites, exception capturée pour B06 | Voir les fiches B05 et B06 pour les étapes et résultats. |

Profil de la copie identique au profil versionné. Python, Docker, YAML, JSON, Markdown et Groovy Scripting présents. Validation sémantique Groovy par IDE non établie, pipeline exercé sur la pile réelle jetable. Les six alertes Markdown de la copie incomplète portent sur les liens de l’ADR 002, dont les cibles existent dans le worktree. Aucun outil autonome de typage ou de lint Python identifié.

## Portée et surveillance

Le [guide technique](../../../../../ci/README.md) fixe le point de départ de la garantie stop à la lecture de génération. Avant cette lecture, un watch dans Config.read peut encore acquérir la génération suivante. Confirmer cette limite de M02 avec le métier avant bascule. Le cas couvert et l’annulation de retry B04 restent testés. Pour les pointes remplacées entre deux scans, respecter la limite de l’ADR. Vérifier l’arrêt du prototype et la conservation du registre v3 hors import, le test actuel utilisant seulement un fichier factice.

Compléments hors périmètre figé, sans nouvelle obligation de livraison. Tester le renommage d’un job (ci/registry.py:82-85 impose le nom historique pour retry), la récupération du compte après interruption de l’installation avant sauvegarde du secret (ci/jenkins/init.groovy:30-40) et les refus si le contrôleur devait héberger d’autres jobs. Versionner le Jenkinsfile témoin avant 026. Superviser l’âge des unknown via status, scan pouvant rester silencieux, les expirations et le temps de détection. ci/client.py:67-91 compare jusqu’à P × (Q + H) entrées pour P demandes en attente, Q entrées de file et H builds. Une mesure sur historique long compléterait le petit jeu actuel.

## Arbitrage des preuves

Avis qa_nonfunctional défavorable sur la reprise et la portée des journaux. Q03 retenue. Entre build/validation/ide025j4/results.json et ide5/audit.json, 16 empreintes identiques dont Jenkinsfile et Compose. Les cinq changements concernent __main__.py, client.py, credentials.py, measure.py et test_ci.py. Les images du contrôleur relevées par les mesures diffèrent. Les durées de jenkins009/discover.log restent historiques. Le test accéléré est prévu par CI-1, la pleine durée n’est pas ajoutée aux exigences.

La vérification de confidentialité requise porte sur les journaux disponibles. qa_securite a relu measure5.log et les chemins de journalisation, ci/test_ci.py:252 contrôle le registre. Aucun secret apparent. L’absence de collecte exhaustive des sorties internes de Jenkins et Docker limite cette conclusion. Compléter lors des essais de reprise par des témoins synthétiques et un bilan expurgé, sans imposer de collecte de journaux sensibles. Aucune fuite démontrée.

## Registre et déroulement

[Mandats](../../cycles/005/missions.json) contrôlés par python tools/workflow.py --missions docs/stories/025/cycles/005/missions.json, code 0 avant chaque lot. Audit5 dès 23 h 08, 35 minutes maximum. Contextes vierges distincts, identifiants v5 suivis du suffixe de chaque profil qa_, six minutes au plus par mission. Modèles et coûts non relevés. Lecture seule Git, PowerShell et Python, aucune écriture produit. Heures locales et durées approximatives.

| Début | Profils | Durée par rôle | Résultat |
|---|---|---|---|
| 23 h 09 | perimetre, metier | 1 à 2 min | Cartographie et critères, limite avant possession |
| 23 h 10 | architecture, robustesse | 1 à 2 min | Contrats et défaillances, B05 et B06 |
| 23 h 11 à 23 h 13 | regression, securite, performance | 1 à 2 min | Impacts, contrôles et mesures Jenkins, un lancement différé faute de place |
| 23 h 14 | couverture | 1 min | Oracles C1 à C5 et limites |
| 23 h 15 à 23 h 17 | statique puis execution et nonfunctional | 1 min | Inspection, tests et CI-1, reprise des analyses spécialisées des mêmes preuves |

Pas de vague 5 en audit. Écritures du coordinateur limitées au registre, aux preuves build/validation/audit5-* et au dossier d’audit. L’accès Git à un répertoire temporaire dédié a échoué avant initialisation (accès refusé, 128). Le scénario B05 utilise des métadonnées synthétiques sans dépôt actif. Aucune intervention sur un service, aucun nettoyage ni publication.

## Traçabilité et gouvernance

Vague 6, 23 h 19, environ une minute par spécialiste. qa_trace confirme la concordance des 21 fichiers avec la copie et l’export, les limites des reçus sans journal unittest brut, le caractère nouveau des constats sans régression datée et le maintien de la correction B04. Les sondes du coordinateur sont corroborées par lecture statique, sans rejeu indépendant. Le contrôle inaccessible aux cycles 003 et 004 est désormais disponible. C5 demande confirmation métier avant toute extrapolation à la phase précédant la prise de possession.

qa_governance confirme la séparation auteur et relecteur, les 124 chemins initiaux et le budget déclaré. Aucun dépassement de mandat établi, isolation technique et coûts non vérifiables. Git rev-parse HEAD, git diff --cached et git status --short --untracked-files=all recontrôlés avant verdict. Empreinte du diff suivi et empreintes des 21 fichiers inchangées. Aucun autre cycle lancé.

À 23 h 20, qa_synthese confirme en 40 secondes le NO GO. Décision retenue par audit5 à 23 h 21. Les contrôles B05 et Q02 peuvent partager une tâche avec relecture qa_robustesse et contrôle qa_statique obligatoire. L’intégration reste une décision de l’équipe.

## Conversion et vérification finale

v5planification de 23 h 21 à 23 h 23, contexte vierge, environ deux minutes. Contrôle initial code 0, prochain numéro 011. Trois prompts UTF-8 créés dans docs/stories/025/story, aucun exemple HTTP requis pour ces changements internes. Aucun constat résolu par la planification.

| Constats | Tâche | Décision | Dépendances et profils |
|---|---|---|---|
| B05 et Q02 | 011 | Création P0, même fonction, deux oracles | Aucune. story_realisation, qa_robustesse et contrôle obligatoire qa_statique |
| B06 | 012 | Création P0 | Aucune. story_realisation et qa_robustesse |
| Q03 | 013 | Création P0 | Aucune. story_realisation et qa_robustesse |
| Q01 | 005 | Réemploi P1 sans modifier le prompt historique | 003, 004, 006, 007 et 009 terminées. fix_outillage et qa_statique |

Les quatre tâches sont disponibles. Commencer par 011 puis 012, 013 et 005. Ordre par priorité et numéro, sans dépendance formelle supplémentaire sur 005. Les trois P0 partagent ci/test_ci.py et demandent des interventions successives. Reprendre 005 sur l’état final en tenant compte de la disponibilité rétablie de l’export.

Depuis la racine, python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/025/validation/20261222-2321-8661456/index.md --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 025, codes 0. Profils et liens vérifiés. État final de 133 chemins, six pièces d’audit et trois prompts supplémentaires. Diff suivi, 005 et fichiers ci/ inchangés. Coordination audit5 de 23 h 08 à 23 h 24 environ, 16 minutes. Aucune exécution des tâches générées.

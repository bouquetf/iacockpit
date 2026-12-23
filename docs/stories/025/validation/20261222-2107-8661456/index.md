# Story 025 - NO GO

22 décembre 2026, audit Jenkins de story/025-ci sous .worktrees/025. Base commune et HEAD 8661456772fb0cf324223c83443c0154e36165ee. La relance annulée retourne un faux succès. L’inspection obligatoire reste indisponible.

- Cause stable : ci.cli.retry-cancelled-success
- Cause stable : ci.quality.inspection-unavailable

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B04](B04.md) | P1 | à corriger | story_realisation | - | Rendre une annulation de retry observable |
| [Q01](Q01.md) | P1 | contrôle bloqué | fix_outillage | [B04](B04.md) | Inspecter la version finale dans un projet indexé |

## Périmètre et preuves

git merge-base 8661456 HEAD, git diff --cached vide, git diff et git diff 8661456 identiques, git status --short --untracked-files=all initial de 93 chemins dont 82 non suivis. Inclure explicitement les 21 nouveaux fichiers ci/ et l’ADR 002, les guides, spécifications, plan et stories 025–029. Les traces de préparation, cycles et validations sont documentaires. Exclure les changements étrangers .idea/.name, vcs.xml et inspectionProfiles/Project_Default.xml. Aucun changement de code applicatif, contrat du cockpit ou client généré, aucune migration de sa base. UI non applicable, Jenkins standard sans personnalisation de parcours. Java, React, Gradle, npm et Playwright hors cible selon [qualité](../../cycles/003/qualite.md). Le packaging consiste à construire le contrôleur depuis ci/jenkins avec Compose.

| Critère | Risque et attendu | Résultat et preuves |
|---|---|---|
| C1 | Projet autonome, persistance, réseaux séparés et 0+1+1 | Conforme. ci/test_cluster.py:98–184 vérifie graphes réel et altérés, permissions, recréation, file review et historique main. L’installation et l’arrêt sont décrits dans [le guide](../../../../../ci/README.md). |
| C2 | Deux SHA, unicité concurrente et refus avant agent | Conforme. Index unique ci/registry.py:29–30, tests ci/test_ci.py:39–114,271–294 et six paramètres invalides ci/test_cluster.py:185–193. |
| C3 | Reprise après réponse perdue, relance liée et état visible | Échec B04 malgré la réussite nominale. ci/test_ci.py:282–323 retrouve deux demandes sans réémission et relance le SHA initial après progression. ci/client.py:60–85 corrèle file et historique. La file review est vérifiée après recréation sans suivre ce job différé à son terme. |
| C4 | Détection, capacité et échéance cumulée | Conforme au [protocole](../../cycles/003/non-fonctionnel.md), voir mesures. ci/test_ci.py:271–340 interrompt un agent puis le contrôleur dans deux scénarios distincts. |
| C5 | Lecture seule, pipeline de confiance, arrêt concurrent | Conforme dès possession. ci/source.py:64–144 lit les refs, ci/test_ci.py:120–141,158–211,244–269 vérifie l’arrêt hors ligne, avant POST et pendant réponse. Le témoin candidat non versionné couvre une lecture directe. Aucun checkout dans ci/jenkins/Jenkinsfile:1–17. |

[Audit précédent](../20261222-1701-8661456/index.md). B03 résolu sur le moteur de remplacement, la perte d’agent et la reprise conservent une expiration ABORTED visible. M02 résolu pour le cas déclaré après possession. La génération précède le verrou et la vérification couvre l’écriture réseau sous transaction (ci/registry.py:37–69, ci/client.py:40–45). Une commande entrant dans le registre après stop, même démarrée plus tôt, est une nouvelle possession selon ci/README.md:70. Les POST déjà émis restent sous Jenkins. B04 concerne le diagnostic d’une relance annulée avant insertion. Q01 reconduit avec preuves nouvelles. Les tâches 001–004 concernent le prototype archivé, les anciens résultats ne certifient pas Jenkins.

## Qualité et exécution

Même révision locale et environnement. Depuis la racine, comparaison Python hashlib SHA-256 des fichiers git ls-files --others --exclude-standard ci avec les deux manifestes et HEAD, code 0, 21 sur 21, stable. Résultats réutilisés du 22 décembre, build/validation/jenkins007/report.json (20 h 49 à 20 h 52), discovery.txt, versions.txt, stats.txt, extra.txt et build/validation/ide025j/results.json (20 h 56). Aucune relance du cluster ni intervention IDE dans cette passe.

| Outil et cible | Méthode | Code | Erreurs / avertissements | État et preuve |
|---|---|---|---|---|
| Python 3.13.7, ci/ | python -m compileall -q ci | 0 | 0 / 0 affiché | 0,094 s, compilation incrémentale possible |
| Python, Git 2.45.1.windows.1 et Docker Linux 29.9.2 | python -m unittest discover -s ci -v | 0 | 0 / inconnu | OK en 103,511 s, 20 tests recensés séparément et confirmés par [007](../../cycles/003/task-007.md), aucun saut signalé, journal filtré |
| Compose 5.6.1 | docker compose -f ci/compose.yaml config -q | 0 | 0 / inconnu | [005](../../cycles/003/task-005.md) et résultats IDE |
| Jenkins LTS 2.580.3 et deux agents | python -m ci measure | 0 | 0 / inconnu | 45,624 s, huit succès et intervalles dans report.json |
| JetBrains version inconnue, Project Default attendu | get_file_problems errorsOnly=false | sans code | inconnus, faibles inclus | Q01 bloqué, 21 introuvables |
| Git, diff suivi | git diff --check 8661456 | 0 | 0 / 1 notification | Conversion LF vers CRLF du profil IDE étranger, hors produit |

Code, commentaires et tests en anglais. Aucun commit nouveau. Reproduction B04 par python -B - en mémoire, sortie 0 et triplet 0 1 1. Premier essai sur disque interrompu avant assertion par ACL Windows, code 1. Le parent a confirmé le retrait du temporaire vide.

## Revue de conception

Git, registre durable, transport et ordonnancement ont des responsabilités distinctes. jobs.json étend les branches sans changer le code de production. Une seule implémentation du client, doublures d’interruption dans ci/test_ci.py:105–114,145–157. Le contrat de retour ambigu de retry explique B04. Deux opérations submit et lookup suffisent au registre. Le couplage direct Jenkins et SQLite reste testable sans couche supplémentaire. La liste des jobs fait autorité commune. Pour une extension future, vérifier également les clés avec valid_ref car ci/jenkins/init.groovy:56 accepte une syntaxe plus large que ci/source.py:15–19. Garde transactionnelle limitée à l’envoi, pas de moteur concurrent ni d’abstraction de build anticipée.

## Mesures non fonctionnelles

| Risque et seuil | Méthode et valeurs | Décision |
|---|---|---|
| CI-1, <60 s, une par branche et deux globalement | Dépôt synthétique, main et review, publication à confirmation. Échauffement 1,959 s maximum puis maxima 1,564 / 1,740 / 1,892 s, pic 2 pour chaque paire, quatre builds par job. | Conforme sur huit SHA, aucun chevauchement par branche ou agent. |
| Interruption, budget 1 800 s cumulé | Timeout du pipeline après validation avant node, hors file préalable. Perte d’agent, deux expirations entre 15 et 25 s pour 15 s. Redémarrage contrôleur, expiration entre 30 et 39 s pour 30 s, un seul démarrage. | Conforme en accéléré. Durées exactes de [006](../../cycles/003/task-006.md) antérieures au dernier état, aucune mesure pleine durée. |
| Ressources, sans seuil | Démarrage construction comprise 7,393 s, nettoyage 2,190 s. Échantillon initial CPU contrôleur 129,89 %, agents 257,06 et 242,53 %. Dernier relevé mémoire 957,9 + 169,3 + 173 Mio. | Mesures locales incluant caches, acquisition à froid non isolée. Parent confirmant les seules trois piles préexistantes à 21 h. |
| Séparation, refus et confidentialité | Volumes distincts, clés en lecture seule côté agents, boucle locale, refus anonyme et administration, six refus de paramètres avant node. Aucun marqueur de secret relevé dans les cinq pièces Jenkins. | Conforme pour métadonnées. Aucun contrôle externe des vulnérabilités, pas de garantie sur l’intégralité des journaux bruts. |

Surveiller l’âge des états unknown et le temps de scan. En présence de P demandes non résolues, B builds et Q entrées, ci/client.py:61–85 charge tout l’historique concerné, jusqu’à P×(B+Q) comparaisons. Aucun dépassement observé. Hors critères actuels, mesurer à plus grande échelle, suivre review jusqu’au terme après reprise, versionner le témoin candidat avant #026, simuler une vraie base v3 avant initialisation, documenter la récupération après interruption de création de compte et limiter les extraits de console lors d’échecs. Vérifier humainement les diagnostics, l’arrêt de l’ancien observateur et la conservation du registre v3 avant bascule. Décision d’intégration à l’équipe.

## Missions et avis

[Registre](../../cycles/003/missions.json) contrôlé par python tools/workflow.py --missions docs/stories/025/cycles/003/missions.json, code 0 avant délégations. Coordination vj dès 20 h 58. Chaque spécialité qa_ a un contexte vierge distinct et un identifiant vj suivi du suffixe du profil. Modèles et coûts non relevés. Relectures en lecture seule, sans écriture produit, outils Git, PowerShell et Python, heures et durées approximatives.

| Début | Spécialités | Durée du groupe | Résultat |
|---|---|---|---|
| 20 h 58 | perimetre et metier | 1 min | Diff, critères, ambiguïté avant possession, limites du témoin et de la reprise |
| 21 h 00 | architecture et robustesse, regression et securite, performance | 4 min | B04 confirmé, séparation, compatibilité, volumétrie |
| 21 h 03 | couverture | 1 min | Lacune B04. Demande de mesure pleine durée et témoin versionné examinée ci-dessous |
| 21 h 04 | statique puis execution et nonfunctional, reprises robustesse, securite, performance | 2 min | Réexamen des preuves à contenu constant. Q01 bloqué, CI-1 conforme. Pas de vague 5 |

Arbitrage du coordinateur avec robustesse et performance. L’expiration accélérée est expressément prévue au protocole figé ligne 5. Les tests de graphe et le chargement du script de confiance (ci/jenkins/init.groovy:59–62) couvrent l’indépendance sans extraction du code, malgré les limites du témoin. Aucune exigence ajoutée.

## Traçabilité et gouvernance

[Première édition](../20261222-1618-8661456/index.md). Le suivi des sondes et la remise à zéro du délai concernaient le prototype. La traçabilité indépendante confirme l’identité des manifestes, reproduit B04 en mémoire et constate l’indisponibilité de l’inspection sur les trois éditions. Faire confirmer la frontière choisie pour C5, la phase de lecture de configuration avant ouverture du registre est explicitement hors garantie de M02.

Gouvernance indépendante favorable sur les mandats et la séparation des auteurs et relecteurs. Premier cycle Jenkins sur deux possibles après migration, aucune boucle lancée. Les coûts et appels historiques ne sont pas vérifiables. Au 22 décembre, estimations individuelles arrondies en minutes de présence active, hors attentes entre reprises, d’après les échanges du coordinateur. perimetre 1, metier 1, architecture 1, robustesse 2, regression 1, securite 1, performance 2, couverture 1, statique 1, execution 1, nonfunctional 1. Vague 6 à 21 h 06, trace et governance moins d’une minute chacune, puis synthese environ une minute. Budget déclaré de huit minutes par profil, modèles non relevés.

Verdict indépendant de synthese confirmé par vj, NO GO pour B04 et Q01. Audit sans correction ni publication externe. Écritures documentaires du coordinateur limitées au registre, au brouillon build/validation/vj-review.md, à cet index et aux deux fiches.
## Conversion et vérification finale

vjplanification, contexte vierge de 21 h 07 à 21 h 08, environ une minute. Le contrôle initial de controle.py (code 1) a détecté B04 sans attribution et le prérequis manquant de Q01. B04 donne 009 créée après 007 terminée, story_realisation et qa_robustesse. Q01 réutilise 005 pour fix_outillage et qa_statique avec lien actualisé et dépendance sur 009 ajoutée à 003, 004, 006 et 007. Seule 009 est disponible. L’inspection dépend toujours d’une instance dédiée indexée. Ni exemple HTTP pour cette CLI, ni exécution des prompts.

Le planificateur confirme les sorties 0 de python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/025/validation/20261222-2107-8661456/index.md --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 025. Ordre 009 puis 005. Coordination vj de 20 h 58 à 21 h 09, environ onze minutes.

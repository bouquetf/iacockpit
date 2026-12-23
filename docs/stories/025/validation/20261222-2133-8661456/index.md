# Story 025 - NO GO

22 décembre 2026, story/025-ci dans .worktrees/025. HEAD et base commune 8661456772fb0cf324223c83443c0154e36165ee. L’inspection obligatoire du contenu final reste indisponible. B04 résolu.

- Cause stable : ci.quality.inspection-unavailable
- Blocage externe : oui

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [Q01](Q01.md) | P1 | contrôle bloqué | fix_outillage | - | Obtenir les diagnostics du worktree indexé |

## Périmètre et critères

Depuis la racine, git merge-base 8661456 HEAD, git diff --cached vide, git diff et git diff 8661456, git status --short --untracked-files=all initial de 109 chemins. Neuf documents suivis modifiés (guides, spécifications, plan et stories 025 à 029), 21 fichiers ci/ et 75 documents non suivis dont ADR 002 et pièces du workflow. Inclure explicitement ci/ lors de la revue de livraison. Préserver les quatre écarts étrangers .idea dont db-forest-config.xml absent, .name, vcs.xml et inspectionProfiles/Project_Default.xml. Aucun changement de code applicatif, contrat du cockpit, base utilisateur ou client généré. UI non applicable, CLI et Jenkins standard sans personnalisation. Java, React, Gradle, npm et Playwright hors cible selon [qualité](../../cycles/004/qualite.md). Le packaging construit le contrôleur depuis ci/jenkins avec Compose.

| Critère | Risque et attendu | Résultat et preuves |
|---|---|---|
| C1 | Projet autonome, persistance, isolation et 0+1+1 | Conforme. ci/test_cluster.py:98–184 vérifie graphes réel et altérés, permissions, recréation, file review et historique main. [Installation et arrêt](../../../../../ci/README.md). |
| C2 | Deux SHA, unicité concurrente et refus avant agent | Conforme. Index unique ci/registry.py:29–30, tests ci/test_ci.py:40–120,309–360 et six paramètres invalides ci/test_cluster.py:185–193. |
| C3 | Reprise après réponse perdue, relance liée et état visible | Conforme. ci/test_ci.py:142–177,309–360 et ci/client.py:60–85 couvrent annulation, corrélation file et historique, relance sur SHA initial. File review vérifiée après recréation sans suivre ce job différé à son terme. |
| C4 | Détection, capacité et échéance cumulée | Conforme au [protocole](../../cycles/004/non-fonctionnel.md). ci/test_ci.py:309–378 interrompt un agent puis le contrôleur dans deux scénarios distincts. |
| C5 | Lecture seule, pipeline de confiance, arrêt concurrent | Conforme dès possession. ci/source.py:64–144 lit les refs, ci/test_ci.py:121–141,179–223,236–249,282–308 vérifie l’arrêt hors ligne, avant POST et pendant réponse. Témoin candidat non versionné. Aucun checkout dans ci/jenkins/Jenkinsfile:1–17. |

[Audit précédent](../20261222-2107-8661456/index.md). B04 résolu par 009. ci/__main__.py:40–47 distingue une annulation avant réservation du doublon automatique. B04-before.log puis B04-after.log donnent 0 1 1 puis 1 1 1. Diagnostic stderr, aucun enfant ni POST supplémentaire, parent conservé, scan idempotent et nouvelle relance liée après progression. Interclassement simulé, intégration Jenkins réelle. B03 reste couvert par les expirations accélérées. [M02](../20261222-1701-8661456/M02.md) exclut explicitement l’arrêt antérieur à la possession. La génération précède le verrou et la vérification couvre l’écriture réseau sous transaction (ci/registry.py:37–69, ci/client.py:40–45). Réserve métier examinée, une commande encore dans Config.read qui ouvre le registre après stop peut soumettre selon ci/README.md:70. Faire confirmer cette frontière avant bascule. Les POST déjà émis restent sous Jenkins. Les résultats du prototype 001–004 ne certifient pas Jenkins.

## Diagnostics et commandes

Racine Windows, même environnement et contenu. Vérification Python hashlib SHA-256 des fichiers git ls-files --others --exclude-standard ci, code 0, HEAD et 21/21 identiques à build/validation/ide025j4/results.json et à la combinaison de jenkins007/report.json (18) et jenkins009/hashes.txt (__main__.py, test_ci.py, README.md). Résultats réutilisés sous build/validation/jenkins009 le 22 décembre entre 21 h 10 et 21 h 15, [reçu 009](../../cycles/004/task-009.md) et [005](../../cycles/004/task-005.md). Aucun redémarrage de pile ou intervention IDE pendant cet audit.

| Outil et cible | Méthode | Code | Erreurs / avertissements | État et preuve |
|---|---|---|---|---|
| Python 3.13.7, ci/ | python -m compileall -q ci | 0 | 0 / 0 affiché | compile.log, cache possible |
| Python, CLI | python -m unittest ci.test_ci.MonitorTest -v | 1 puis 0 | 1 échec puis 0 / 0 affiché | monitor-before.log et monitor-after.log, 17/17 après |
| Python, Git 2.45.1.windows.1 et Docker Linux 29.9.2 | python -m unittest discover -s ci -v | 0 | 0 / 0 affiché | discover.log:399–402, 21 tests en 105,149 s, aucun saut |
| Compose 5.6.1 | docker compose -f ci/compose.yaml config -q | 0 | 0 / 0 affiché | compose.log |
| Jenkins LTS 2.580.3 et deux agents | python -m ci measure | 0 | 0 / 0 affiché | measure.log:56–109, 45,510 s, huit succès |
| JetBrains version inconnue, Project Default attendu | get_file_problems errorsOnly=false | sans code | inconnus, faibles inclus | Q01 bloqué, 21 introuvables à 21 h 20 |
| Git, diff suivi | git diff --check 8661456 | 0 | 0 / 1 notification | Conversion LF vers CRLF du profil IDE étranger, hors produit |

Versions d’environnement complémentaires selon jenkins007/versions.txt. Code, commentaires et tests en anglais. Aucun commit nouveau.

## Revue de conception

Observation Git, admission durable et transport séparés. jobs.json étend les branches sans changer le code de production. Une seule implémentation du client, doublures d’interruption dans ci/test_ci.py. Deux opérations submit et lookup suffisent au registre. Le couplage direct Jenkins et SQLite reste testable. Autorisation commune et contrôles défensifs du SHA, pas de moteur concurrent ni d’abstraction de build anticipée. Deux pistes pour les évolutions futures, rapprocher la validation des clés Groovy (ci/jenkins/init.groovy:53–58) de valid_ref (ci/source.py:15–19) avant extension et isoler Cluster si le banc ci/measure.py:12 doit être distribué sans ci/test_cluster.py.

## Mesures non fonctionnelles

| Risque et seuil | Méthode et valeurs | Décision |
|---|---|---|
| CI-1, <60 s, une par branche et deux globalement | Dépôt synthétique, main et review, publication à confirmation. Échauffement 1,992 s maximum puis maxima 1,993 / 1,837 / 1,678 s, pic 2 pour chaque paire, quatre builds par job. | Conforme sur huit SHA, aucun chevauchement par branche ou agent. |
| Interruption, budget 1 800 s cumulé | Timeout du pipeline après validation avant node, hors file préalable. Perte d’agent, deux expirations à 15,558 et 15,548 s pour 15 s. Redémarrage contrôleur, expiration à 30,669 s pour 30 s, un seul démarrage. | Conforme en accéléré. discover.log:60–61,153, aucune mesure pleine durée. |
| Ressources, sans seuil | Démarrage construction comprise 7,314 s, nettoyage 2,266 s. Après échauffement, contrôleur 0,61 % et 973,1 Mio, agents 0,54 % et 175,6 Mio puis 0,53 % et 185,6 Mio (measure.log:60–62). | Mesures locales incluant caches, acquisition à froid non isolée. Échantillon ponctuel. |
| Séparation, refus et confidentialité | Volumes distincts, clés en lecture seule côté agents, boucle locale, refus anonyme et administration, six refus de paramètres avant node. | Conforme pour métadonnées. Aucun contrôle externe des vulnérabilités, pas de garantie sur l’intégralité des journaux bruts. |

Surveiller l’âge des états unknown et le temps de scan. En présence de P demandes non résolues, B builds et Q entrées, ci/client.py:61–85 charge tout l’historique concerné, jusqu’à P×(B+Q) comparaisons. Aucun dépassement observé. Hors critères actuels, mesurer à plus grande échelle, suivre review jusqu’au terme après reprise, versionner le témoin candidat avant #026 et simuler une vraie base v3 avant initialisation. Vérifier humainement les diagnostics, l’arrêt de l’ancien observateur et la conservation du registre v3 avant bascule. Décision d’intégration à l’équipe.

## Arbitrages de couverture et missions

Le critère C3 demande de conserver la file. Le test vérifie l’identifiant avant et après recréation, sans prouver le terme de ce job précis. Pour C4, l’assertion à moins de 39 s après interruption à 7 s pourrait accepter une réinitialisation, mais la mesure réelle de 30,669 s exclut un délai neuf de 30 s après au moins 7 s. Pour durcir le test, interrompre à 15 s. Compléments facultatifs, scanner deux fois le même SHA sur deux branches et vérifier deux admissions distinctes, contrôler les journaux avec des témoins synthétiques. Pas de nouveau seuil ni de défaut confirmé sur ces cas.

[Registre](../../cycles/004/missions.json) contrôlé par python tools/workflow.py --missions docs/stories/025/cycles/004/missions.json, code 0 avant lancements. Coordination vjx dès 21 h 23. Chaque spécialité qa_ a un contexte vierge distinct et un identifiant j4 suivi du suffixe du profil, budget huit minutes. Modèles et coûts non relevés. Relectures en lecture seule, sans écriture produit, outils Git, PowerShell et Python, heures et durées approximatives.

| Début | Spécialités | Durée active par rôle | Résultat |
|---|---|---|---|
| 21 h 23 | perimetre et metier | 1 à 2 min | Diff et critères, limite avant possession |
| 21 h 25 | architecture et robustesse | 1 min | Conception et frontière de M02 |
| 21 h 26 | regression et securite puis performance | 1 à 2 min | Bascule v3, confidentialité, volumétrie |
| 21 h 28 | couverture puis statique | 1 min | Limites d’oracle, Q01 confirmé |
| 21 h 30 | execution, nonfunctional | 1 à 2 min | Suites et mesures à contenu identique |
| 21 h 30 | reprises robustesse, securite, performance | environ 1 min | Contrôle indépendant des mesures, interruption, isolation et journaux |

Aucune vague 5 en audit. Les quatre projets de test successifs de discovery ont été nettoyés. L’image contrôleur est construite quatre fois avec cache possible (discover.log:3,98,190,297). Aucune trace de mot de passe ou d’autorisation repérée par recherche partielle dans les journaux 009. Aucun typage ou lint Python configuré repéré. Écritures du coordinateur limitées au registre, à build/validation/vjx-review.md et au dossier d’audit.

## Traçabilité et gouvernance

Vague 6, 21 h 31, environ une minute par spécialité. qa_trace confirme les empreintes des 21 fichiers et les preuves de résolution de B04. Les causes du cycle 002, expiration orpheline et arrêt concurrent, restent couvertes sur métadonnées après acquisition. Même indisponibilité IDE aux cycles 002 et 003, avec preuve renouvelée en 004. qa_governance confirme la séparation des auteurs et relecteurs pour 005 et 009 et la validité du registre. Aucun dépassement de mandat démontré. Isolation effective et coûts non vérifiables. Second et dernier cycle Jenkins autorisé. Aucune reprise automatique.

Synthèse indépendante j4synthese à 21 h 32, environ une minute. NO GO confirmé par vjx pour Q01 seule. Le libellé de C5 est plus large que la garantie technique documentée. Vérifier la frontière avec le métier avant bascule, sans rouvrir le cas M02 explicitement borné. Aucun incident reproduit avant possession.

## Conversion et vérification finale

j4planification en contexte vierge de 21 h 33 à 21 h 34, environ une minute. Contrôle initial code 0, Q01 → 005. Réemploi de 005 avec le lien actualisé et le blocage externe, aucune création. P1, fix_outillage puis qa_statique. Dépendances 003, 004, 006, 007 et 009 terminées. Seule tâche disponible dans le plan, son exécution attend une instance dédiée indexée ou un export Inspect Code équivalent. Aucun exemple HTTP nécessaire pour cette CLI. Aucune exécution.

Depuis la racine, python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/025/validation/20261222-2133-8661456/index.md --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 025, codes 0. Liens vérifiés. Coordination vjx de 21 h 23 à 21 h 34, environ onze minutes. Aucun correctif, commit ou envoi externe.

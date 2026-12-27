# Tâche 003 — qualification et décision locale

Cycle 003, le 25 décembre 2026 à partir de 08h38, HEAD 97325e7bd8df14c89da8e64073d6458e58071605 sur story/027-evidence. Périmètre des 26 fichiers modifiés et non suivis de ci/ et docs/guides/workflow.md. SHA-256 `1a9673c164c31a9cf2e9767fdc28d54a6eccc5c49cbc3ceec00fd1c212d2138b` sur concaténation triée par chemin des chemins UTF-8 suivis de NUL et des SHA-256 binaires du contenu local. La révision passée aux sondes désigne l’application de référence. Les branches et SHA de combinaison sont synthétiques. Le code de contrôle est celui du worktree.

## Exécution

Auteurs a3 et reprise a3b après contrôle i3. Mandats et budgets dans [le registre](missions.json). Profils du dépôt sans substitution de modèle demandée. Tous les essais Jenkins et navigateur ont été lancés en série par le coordinateur. Aucune intervention sur une instance partagée. Les sondes isolées des auteurs montrent avant correction le motif brut sur les deux phases et le blocage des deux démarrages avec dossier vide ou brouillon seul. Après correction les sorties sont filtrées, la substitution est rejetée et les deux démarrages avec admission simulée réussissent après intervention explicite. Aucun déplacement de données utilisateur.

| Commande depuis la racine du worktree | Résultat et limites |
|---|---|
| `python -B -m unittest ci.test_build.BuildTests.test_lost_agent` | 0, un test en 579,417 s avant reprise. Résumé exact à 80 et 120 colonnes. Le type interne restait sur la console du courtier. |
| `python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --concurrency` | 0, [mesures individuelles](mesures.md), antérieures à la correction du journal sur erreur. |
| Même commande avec `--copies 2` puis `--boundaries` | 0 et 0, [versions et relevés](qualification.md). Deux fois 47 cas et 14 contrôles axe sur paquets distincts. Trois refus d’architecture. |
| Exports réels et trois constructions en série | [Classement des témoins](diagnostics-temoins.md) sur signaux isolés, aucun verdict global. |
| `python -B -m unittest ci.test_broker ci.test_runner` | 0, 76 tests en 38,812 s. Motif filtré, substitution refusée, compteurs conservés. |
| `python -B -m unittest ci.test_ci ci.test_broker` | 0, 103 tests en 139,991 s. Précontrôle v4 et récupération explicite sur registre jetable, v1/v2 conservés. |
| `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` | 0, 132 tests en 2 464,613 s, aucun saut signalé. Inclut les deux suites de B05, non relancées en commande séparée tant que les prérequis sont ouverts. Ne pas additionner ces suites. |
| `python -B tools/workflow.py` et `git diff --check` | 0, 19 skills et 37 profils, avertissements LF vers CRLF pour ci/evidence.py et ci/test_build.py. |

À la dernière perte d’agent, phase package de fd1474504c064ecb890cfab0681b6a27 sur 7f4321d87968e66466eef2b66316ad73fbb46b4f, ligne publique `package BLOCKED 4839 ms runner or admission unavailable` au format du résumé. Rejeu 14f90ba1bfa445338901b85e530385c8 terminé en 116 s. Deux reprises, nettoyage et lien parent contrôlés. Les sorties du courtier n’impriment plus le type de l’exception. Limite distincte à signaler pour la diffusion des journaux de tests, ci/test_build.py:448 imprime encore un dictionnaire interne avec le nom d’exception lors du premier scénario quick. Aucune donnée secrète constatée.

## Inspections et conditions de clôture

Deux exécutions d’IntelliJ IU-263.9005.84, temurin-25, `inspect.bat <copie> <copie>/.idea/inspectionProfiles/Project_Default.xml <export> -d <copie>/ci -v2` vers 10h17–10h19, sorties 0. Référence git archive HEAD, seconde copie avec les 26 fichiers locaux, caches séparés. Référence 95 faibles, 27 avertissements, 14 erreurs. Copie 186 faibles, 48 avertissements, 26 erreurs, 1 signal grammatical. Différence exploratoire par fichier, règle, niveau et description, 126 ajouts et un retrait. Les 12 erreurs supplémentaires concernent SqlResolveInspection dans registry.py, test_ci.py et test_broker.py. Grazie signale Otherwise dans release.test.ts. Parmi les autres signaux figurent les dépendances JS non résolues, paramètres inutilisés et signatures Python. Ne pas assimiler cette comparaison partielle à regressions-v1. Aucun signal écarté par défaut. Traitement global et équivalence sur le candidat au titre de 004.

La [validation manuelle](validation-manuelle.md) de B03 et la revue B05 restent à faire sur une installation disponible et sur le même paquet. Pas de PASS authentifié, pas de publication. Les installations des essais sont fermées. Tâche 003 non renommée, 004 dépendante suspendue.

# Story 057 — Audit du 24 décembre 2026 — NO GO

Branche story/057-validation, HEAD, base demandée et merge-base `b10e1de08fffccfe6e7b0a13e5ac4364c8db96b8`. La base historique 9664d2d des études précède l’intégration de 056. [Plan 001](../../cycles/001/plan.json) avec regressions-v1. Premier audit, sans correction. Les décisions de clôture restent suspendues.

- Cause stable : validation.trusted-build.missing
- Cause stable : validation.jetbrains.comparison-unavailable
- Cause stable : validation.summary.inconsistent-input
- Cause stable : validation.summary.cache-write-wait
- Blocage externe : oui

## Périmètre et critères

Index Git vide au départ. Diff local et non suivis inclus. tools/validation_metrics.py mesure, validation_evidence.py indexe, validation_summary.py appelle diagnostics.py de 056 sans modifier son contrat. Trois modules test_validation_* correspondants, guide workflow et skills story-quality-fr et validation-workflow-fr. Tâches 001 et 002 renommées en -done, 003 ouverte, pièces du cycle 001. Les quatre XML .idea modifiés et .idea/.name sont étrangers et préservés. Aucun changement de produit Java, API, droits, migration ou consommateur web. UI non applicable, donc ni parcours, navigateur, axe, Gradle, Checkstyle, npm, ESLint, Docker ni packaging applicatif.

| Exigence et risque | Contrôle et attendu | Résultat et preuve |
| --- | --- | --- |
| C1, comparaison biaisée | local-syntax-v1 avant et après, mêmes entrées et verdicts, temps et appels par phase | Vérifié. 9 lignes témoins, 54 lignes appariées, concordance de 27 comparaisons. test_complete_replays, test_zero_tokens_reuse_and_retry |
| C2, preuve périmée | À référence fixe changer dépendance ou profil, conserver le témoin, rejeter rapport altéré | Partiel, B03 et B04 concernent le consommateur. test_changes_invalidate_only_affected_control, test_corruption_after_persistence_causes_a_miss, test_shared_contract et test_reject_consistently_hashed_but_failed_cached_report |
| C3, couverture insuffisante | Paire modifiée seule recalculée, --full sans cache, promotion locale refusée, build isolé complet unique | Partiel. test_only_affected_tool_rechecked_and_full_verdict_matches et test_full_failure_overrides_exact_cached_success. B03 compromet le verdict complet. Aucune attestation du build de confiance, B01 |
| C4, reprise répétée ou divulgation | Deux attentes, interruption, réception puis rejeu, un seul resume et sortie expurgée | Tests test_wait_twice_interrupt_then_resume_once_across_processes, test_mixed_wait_preserves_completed_results_without_git_or_classification et test_forged_wait_cannot_restore_success_or_disclose_private_values. B04 crée une attente indue. Relances d’agents non mesurées en CI |

## Preuves et diagnostics

Commandes depuis la racine Windows. [Reçu final](../../cycles/001/task-003.md) avec contrôles indépendants i3b/r3b sur le code local. Réutilisation des suites de cet incrément sans nouvelle exécution ni preuve de rattachement CI. Tests ignorés et avertissements des suites inconnus.

| Outil, profil et portée | Méthode | Sortie | Erreurs et avertissements | Statut |
| --- | --- | --- | --- | --- |
| Python 3.13, outils dont 056 | python -B -m unittest discover -s tools | 0 reçu | 0 erreur, avertissements inconnus | 36 tests dont 20 de 057 |
| Python 3.13, cycle | python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 reçu | 0 erreur, avertissements inconnus | 15 tests |
| Python, six sources et tests | python -B - avec ast.parse puis compile en mémoire et collecte des avertissements | 0 | 0 et 0 | syntaxe vérifiée, code, tests et commentaires anglais |
| Workflow et mandats | python -B tools/workflow.py --story 057 et --missions docs/stories/057/cycles/001/missions.json séparément | 0 | 0 signalé | 19 skills, 37 profils |
| JetBrains, Project Default, JDK 25 requis, six fichiers Python | revue du ciblage list_directory_tree et get_file_problems par le parent | inconnu | erreurs, avertissements et faibles inconnus | pending B02, projet principal malgré projectPath, aucun export comparable |

`python -B tools/diagnostics.py --target b10e1de --snapshot` (0) mesure la référence a1ce929ba88c8bb412f99fd2a1b28621dd29f371dd4126f880b4280e8d74fcea et le candidat 8229c5de40d717edd3aee3de7f6d5fb7baac66b10cd4678d4b7a5e86cf49ffb5 avant publication, état global incluant les fichiers locaux. Recalcul indispensable après modification du dossier ou du registre. JetBrains seul comparateur requis ici, version, plugins, indexation et parité du profil inconnus. new, worsened, unchanged, improved, resolved tous inconnus. Aucune paire à transmettre à validation_summary.py, aucun jeton. Suspendre jusqu’à nouvelles preuves. Aucun diagnostic inventé.

## Contrôles non fonctionnels

Windows AMD64, Python 3.13.7. Recalcul en mémoire par python -B - (0) de l’ordre, des métadonnées et résultats du [protocole](../../../../guides/workflow.md#mesure-reproductible). build/057/baseline-final.jsonl SHA-256 d5fc1b61720473c99a87789c0bf51b9efd52fd5b829d560d4f796d29ccbf85ef et build/057/paired/measures.json d6d45710399eefeeddb1fe5cb18dc743a061ec5c5e267c2a14c0a829d9596542. Trois séries alternées de trois paires, défaut à froid puis correction et rejeu à chaud. Tokens indisponibles. Des sous-dossiers temporaires Windows sont illisibles, les deux archives sont lisibles.

| Risque ou phase | Seuil ou appels complet → cache | Réemplois | Médiane ms complet → cache | Écart cumulé ms |
| --- | --- | --- | --- | --- |
| Défaut | 18 → 18 | 0 | 82,015 → 80,542 | +507,9858 |
| Correction | 18 → 9 | 9 | 75,538 → 47,961 | −232,4928 |
| Rejeu | 18 → 0, au moins une économie | 18 | 70,103 → 3,596 | −593,7064 |
| Cohérence | 0 divergence locale sur 27 | C3 externe manquant | — | — |
| Confidentialité et disponibilité | valeurs privées sentinelles absentes, 0 reprise à vide, 1 avec preuve dans le scénario testé | C4 | — | — |

Latences exploratoires de compilation synthétique, sans extrapolation CI. Surveiller les volumes de rapports relus et la taille SQLite, le cache économise la classification mais les empreintes des fichiers restent à calculer.

## Conception et robustesse

Les fonctions de mesure acceptent une horloge et une stratégie substituable au contrat booléen. La politique de promotion reste hors du stockage. Request, EvidenceStore et la synthèse ont des responsabilités distinctes avec une interface par contrôle. Les dépendances de fichiers et SQLite restent locales. La classification de 056 est réutilisée sans duplication. Deux fragilités concrètes dans la coordination de ces fonctions justifient de simplifier la gestion des octets et de séparer les pannes de cache. Aucune abstraction supplémentaire nécessaire.

Sondes de v1r confirmées localement par python -B - (0 pour la reproduction, résultat fonctionnel incorrect). Snapshot Git et écritures simulés, vraie classification. Avec une seule paire en --full, trois lectures de régression donnent regression et une classification. Une lecture saine entre deux lectures de régression donne pass et une classification (B03). Sur paire saine, PermissionError de save seule donne un appel, pending=1 et wait avec jeton (B04). Les essais utilisent des doubles déterministes, sans concurrence réelle. SQLite sérialise la prise en charge. Après interruption entre transaction et réponse, rapprocher manuellement les missions. Ne pas transmettre les rapports privés.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B03](B03.md) | P1 | à corriger | fix_outillage | Aucun | Lier la classification au contenu contrôlé |
| [B04](B04.md) | P1 | à corriger | fix_outillage | [B03](B03.md) | Isoler l’échec du cache dans le même adaptateur |
| [B02](B02.md) | P1 | contrôle bloqué | fix_outillage | [B04](B04.md) | Comparer les inspections du candidat final |
| [B01](B01.md) | P1 | contrôle bloqué | story_realisation | [B02](B02.md) | Attester le build de confiance unique |

## Traçabilité et gouvernance

v1, mandat 35 min à partir de 02 h 08, révision ci-dessus. Quatre places partagées avec le parent et l’audit 058. Passes locales sous quota, sans prétention d’indépendance pour ces passes.

- Vague 1, qa_perimetre et qa_metier. Carte et exigences ci-dessus.
- Vague 2, qa_regression, qa_architecture, qa_securite et qa_performance locales. v1r, qa_robustesse en contexte neuf, vers 02 h 10–02 h 11, lecture seule et sondes Python, B03 et B04. Aucun changement de contrat HTTP ou de droit.
- Vagues 3 et 4, qa_couverture, qa_statique, qa_execution et qa_nonfunctional locales. Matrice, mesures et reçus ci-dessus. Vague 5 exclue en audit.
- Vague 6, qa_trace locale. Premier cycle, aucun audit antérieur à rapprocher. Les preuves synthétiques ne démontrent pas le contrôle de confiance. qa_governance locale. Registre contrôlé, rôles auteur, incrément et relecture séparés sur chaque tâche. Réservation a3b interrompue puis renouvelée selon suivi.md. Aucune intervention sur Jenkins, les fichiers produit ou les réglages IDE. Faire revoir ces passes locales par le parent avant tout GO.

Les sessions déléguées sont sans historique, modèles et coûts non relevés. Seules écritures de coordination prévues dans missions.json, ce dossier et les prompts ouverts. Le parent garde la décision. Aucune correction ni relance automatique.

v1s, qa_synthese indépendante vers 02 h 12–02 h 13, lecture du cycle et des sources. NO GO confirmé. Les sondes B03 et B04 contredisent la relecture favorable de 003 sur deux scénarios absents des suites. Maintenir 003 ouverte et faire revoir humainement les substitutions.


## SHA-256 du contenu audité

```text
cb176e0f47c9f538954aafbdc909fcecb40542926c6c4d3ba3b278126652c655 tools/test_validation_evidence.py
860a6b0154f76977a9218890c10bbe8cc155324f80512cf9f5050c20e0b284be tools/test_validation_metrics.py
b441be833b72193dfa32d40e4648ad9722ca3e936f80947ac101305dd3a68902 tools/test_validation_summary.py
2641fbd435375e4055d60ccc89c841136a0c7f16920e18bb26579602ebea5402 tools/validation_evidence.py
a8bb5aa5cbd773ad241c0de0b3cbe6360a68d2af808c2bf39fadc62e8b3d99bf tools/validation_metrics.py
c4d37c8b9e0c8603796ab519b8ce740ac495aa69f8e0318bbac9a40a352b3c0d tools/validation_summary.py
54bb0545f18a6376bbadc9eec4a7f14e84bc191219c2e3891aa76c42ce3a4a3b .agents/skills/validation-workflow-fr/SKILL.md
1060d5e51c9b83caa7f0ccc675ac2740c98aae254e29711059a1c398ec05fb64 .agents/skills/story-quality-fr/SKILL.md
aa72df75de8a3f9fa75e407a6b599d06f3d8b071a61c26da26fd431a27837ce5 docs/guides/workflow.md
```

## Planification

v1p, qa_planification en contexte neuf de 02 h 13 à 02 h 16, uniquement les prompts 003 à 006. Contrôle préalable controle.py (0), prochain numéro 004. Contrôle strict et cycle.py plan 057 (0). Revue des liens et des profils. Aucune clôture nouvelle.

- B03 → création 004, seule disponible dans le plan.
- B04 → création 005 après 004, même adaptateur.
- B02 → création 006 après 005 et sur preuve JetBrains disponible. Suivre la synthèse locale du guide avant toute reprise.
- B01 → réemploi 003 après 002 déjà close et 006. Métadonnées, dépendances et tiret de titre ajustés. Attestation externe indispensable.

Pause sur blocage externe, aucune exécution automatique. Pour une reprise ciblée uniquement sur mandat explicite et après vérification de la révision, `$validation-workflow-fr story 057 base b10e1de avec corrections fiche docs/stories/057/validation/20261224-021250-b10e1de/B03.md`.

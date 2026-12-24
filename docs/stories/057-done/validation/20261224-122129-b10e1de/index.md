# Story 057 — Audit du 24 décembre 2026 à 12 h 21 — NO GO

Branche story/057-validation. HEAD, référence et candidat local sur b10e1de08fffccfe6e7b0a13e5ac4364c8db96b8. [Plan 002](../../cycles/002/plan.json), politique regressions-v1. Base historique des études 9664d2d antérieure à 056. [Audit précédent](../20261224-021250-b10e1de/index.md).

- Cause stable : validation.trusted-build.missing
- Cause stable : validation.jetbrains.python-regressions
- Cause stable : validation.summary.publication-wait

## Carte et couverture

État initial, git status --short --untracked-files=all, git diff --cached et git diff depuis la racine. Index vide, 8 modifications, 3 suppressions, 36 non suivis. Outils Python de mesure, de stockage et de synthèse et leurs trois suites non suivis. La CLI ajoute une couche au comparateur 056. Guide workflow et skills story-quality-fr et validation-workflow-fr adaptés. Les tâches 001 et 002 passent à -done, 004 et 005 terminées, 003 et 006 ouvertes, cycles et audits locaux. Hors mandat, .idea dont suppression de db-forest-config.xml, modifications XML et .name. Profil d’inspection prélevé dans Git pour les deux copies isolées. UI non applicable, aucun impact Java, web, HTTP, droits applicatifs ou migration. Gradle, Checkstyle, npm, ESLint, packaging applicatif et parcours navigateur exclus.

| Critère et risque | Contrôle et oracle | Résultat |
| --- | --- | --- |
| C1, comparaison biaisée | Mesures appariées, mêmes phases et verdicts, compteurs explicites | Mesures locales ci-dessous, tests test_validation_metrics.py:11,49,64 et [guide](../../../../guides/workflow.md#mesure-reproductible) |
| C2, preuve périmée | À SHA fixe modifier dépendance, profil ou rapport, recalcul ciblé sans succès partiel | test_validation_evidence.py:50,69,74,114 et [004](../../cycles/002/task-004.md) favorables |
| C3, couverture | Comparer au complet sans cache, refuser la promotion locale, attester un seul build isolé | test_validation_summary.py:187,207,223 et a206 concordants localement. B01 et B05 bloquants |
| C4, attente ou fuite | Deux attentes sans sollicitation, une reprise à réception, sortie expurgée | test_validation_summary.py:89,109,133 favorables sur preuve externe. Panne locale après classification non couverte, B06 confirmé. Aucune mesure des agents en CI |

## Preuves techniques

Depuis la racine Windows, JDK 25.0.5.1, Python 3.13.7. Réemploi des reçus [005](../../cycles/002/task-005.md) et [006](../../cycles/002/task-006.md) sur les mêmes sources. Aucune relance de suite ou d’inspection.

| Contrôle et portée | Commande ou méthode | Code | Erreurs, avertissements, résultat |
| --- | --- | --- | --- |
| Python 3.13, synthèse | python -B -m unittest discover -s tools -p test_validation_summary.py | 0 | 13 tests, 0 erreur |
| Python 3.13, outils dont 056 | python -B -m unittest discover -s tools | 0 | 41 tests, 0 erreur |
| Python 3.13, cycles | python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 | 15 tests, 0 erreur |
| Workflow | python -B tools/workflow.py --story 057 | 0 | 19 skills, 37 profils |
| PyCharm 2026.3.2 PY-263.9005.85, PythonCore et Pythonid 263.9005.85, Project Default versionné | deux scans indexés, outils 056 et six ajouts | 0 chacun | référence 0 erreur, 2 avertissements, 6 faibles. Candidat 1 erreur, 44 avertissements, 16 faibles |
| Empreintes | python -B tools/diagnostics.py --target b10e1de --snapshot avant et après collecte | 0 chacun | start.json = end.json |
| Comparaison 056 | python -B tools/diagnostics.py --target b10e1de ../reference.json ../candidate.json avec chemins privés adaptés | 1 | new 53, worsened 0, unchanged 8, improved 0, resolved 0 |
| Synthèse | python -B tools/validation_summary.py --target b10e1de --reports ../reference.json ../candidate.json puis --full | 1 chacun | une paire, un appel par mode, aucun réemploi ni pending, regression, promotion refusée |

Avertissements Python et tests ignorés inconnus. build/057/a206 contient les preuves locales. La sonde python -B - du coordinateur (0) rapproche les huit empreintes candidate-files.json des fichiers sur disque et chaque occurrence de candidate-locations.json avec comparison.json, summary.json et full.json. Les 53 new se répartissent en 35 références non résolues, 12 contrôles de types, 3 imports et 3 paramètres. Aucune alerte inchangée à corriger. Les changements ultérieurs du registre et de la documentation imposent une nouvelle empreinte globale et des rapports frais avant décision sur le prochain candidat.

## Empreintes SHA-256 à la collecte

- reference a1ce929ba88c8bb412f99fd2a1b28621dd29f371dd4126f880b4280e8d74fcea
- candidate ed7025420a4eadf9b06c27df77b62e8aedbd66e68e0c816f24f43e80722e7e5c
- tool 7f5effba4da0fc825aa799e9bb3e4c50aec930e34f26e37f75a58fd3e26b0a38
- version 35bf215e859132e16745fb2667ce5f545eba20fba773711d140277c0a0cc6571
- profile 5fcc819d5de7bb2926a8fd680a6560e5901d8cdff7e0e037a5b1740916b43eb3
- scope bf67a2149fc53462f63aa580cd72d8cd49aa15b0abbbaa45421806d23e0b2c38
- tools/diagnostics.py bad676cdf2674364e2b850c015f0b4c11fb1897728798293f8f8cec052edb846
- tools/test_diagnostics.py e364fde2ee0176378e489b4dd27c49a41f26d8d489857115d81fb7e0cd05dc92
- tools/test_validation_evidence.py cb176e0f47c9f538954aafbdc909fcecb40542926c6c4d3ba3b278126652c655
- tools/test_validation_metrics.py 860a6b0154f76977a9218890c10bbe8cc155324f80512cf9f5050c20e0b284be
- tools/test_validation_summary.py bae6df274d38e177f844494f622697b4284fbbad82210a31c59342d1bcaefb1c
- tools/validation_evidence.py 2641fbd435375e4055d60ccc89c841136a0c7f16920e18bb26579602ebea5402
- tools/validation_metrics.py a8bb5aa5cbd773ad241c0de0b3cbe6360a68d2af808c2bf39fadc62e8b3d99bf
- tools/validation_summary.py edface7ae6ed0efa12e661b30801faf9f14935c08607f3ae49479f87a811fd5f

## Contrôles non fonctionnels

python -B build/057/bench002.py (0), build/057/benchmark002.json, Windows Python 3.13.7, trois paires synthétiques séquentielles, deux contrôles. Les valeurs sont des cumuls en ms. Tokens et coût indisponibles.

| Phase ou risque | Seuil ou appels complet → cache | Réemplois | Durée complet → cache | Écart |
| --- | --- | --- | --- | --- |
| Défaut à froid | 6 → 6 | 0 | 1097,89 → 1021,44 | −76,45 |
| Correction | 6 → 3 | 3 | 1031,49 → 1029,21 | −2,28 |
| Rejeu à chaud | 6 → 0, au moins une économie | 6 | 977,00 → 1045,42 | +68,42 |
| Cohérence | 0 divergence sur 9 | local seulement | 3106,38 → 3096,07 | −10,31 |
| Confidentialité | sentinelles absentes, promotion interdite | tests 005 | droits effectifs non mesurés | cache privé nécessaire |
| Reprise | zéro reprise à vide, une à réception | scénario externe testé | panne locale B06 | échec |

Gain en classifications, sans accélération démontrée. Durée de rejeu optimisé de 345,17 à 354,13 ms par passage contre 311,89 à 344,48 ms. Mesure distincte des compilations synthétiques du guide. Les lectures Git et les rapports restent nécessaires. Suivre durée p95, mémoire selon volume, attentes, réemplois et erreurs locales sans contenu privé. Ne jamais utiliser un cache local comme attestation.

## Conception et rapprochement

Interface de contrôle substituable et limitée dans validation_metrics.py:37–41. FrozenReport fournit la lecture requise par diagnostics.report. La CLI dépend du comparateur et du stockage sans autorité de promotion. SQLite sérialise la prise en charge entre processus. Pas d’abstraction spéculative identifiée. La vérification de compatibilité des paires est répétée dans diagnostics.py:174–178 et validation_summary.py:45–48. Mutualisation éventuelle hors exigence actuelle. En revanche, la confusion entre erreur de sortie locale et indisponibilité externe crée une attente persistante B06. Trois lectures indépendantes et une sonde en mémoire concordent. Après interruption entre transaction et réponse, rapprocher manuellement les missions.

B03 résolu sur les cas de lecture incohérente de 004. B04 résolu sur la panne de cache facultatif de 005. L’indisponibilité de comparaison B02 est levée par a206. Le contrôle 006 reste ouvert car son seuil de zéro régression échoue. B05 regroupe les nouveaux diagnostics du même ensemble Python. B01 demeure en aval selon le [reçu 003](../../cycles/002/task-003.md). Une correction locale reste possible, sans blocage externe exclusif. Aucun appel à Jenkins partagé.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B06](B06.md) | P1 | à corriger | fix_outillage | Aucun | Signaler la panne de publication et permettre la reprise |
| [B05](B05.md) | P1 | à corriger | fix_outillage | [B06](B06.md) | Éliminer les 53 diagnostics nouveaux puis mutualiser le contrôle 006 |
| [B01](B01.md) | P1 | contrôle bloqué | story_realisation | 006 | Attester le build de confiance unique |

## Traçabilité et gouvernance

v202, audit en lecture seule du produit à partir de 12 h 20, plafond de 20 min. [Registre](../../cycles/002/missions.json) contrôlé via python tools/workflow.py --missions docs/stories/057/cycles/002/missions.json (0) avant délégations et verdict. Identifiants v202 suivis du suffixe du profil qa_. Contextes neufs, trois minutes maximum chacun, modèles et coûts non relevés. Deux tentatives refusées faute de place pour securite et performance, chacune acceptée après libération d’une place. Aucune substitution. Outils de lecture locaux, Git et Python, aucune écriture produit.

- 12 h 20–22, vague 1, perimetre et metier. Carte et critères ci-dessus.
- 12 h 22–24, vague 2, regression, architecture, robustesse, securite, performance. B06 convergent. Aucune faille de confidentialité observée sur les pièces examinées.
- 12 h 24, vague 3, couverture. Prolonger le test de panne et faire vérifier par le build de confiance le refus d’un contrôle omis.
- 12 h 24–26, vague 4, statique, execution et nonfunctional. Conformité de l’anglais des six ajouts, diagnostics B05 et seuils ci-dessus. Vague 5 exclue en audit.
- 12 h 26–27, vague 6, trace et governance. B01 persiste depuis 001, B06 distinct de B04. Les preuves 001 seules sont périmées. Séparation auteur et relecteur constatée, aucun dépassement identifié. Le registre ne démontre pas l’isolation effective. Deux dossiers de cycle relevés par governance. Le plan 002 indique attempt=1 après reprise explicite. Aucune boucle lancée par cet audit.
- 12 h 27, synthese indépendante. NO GO confirmé pour B01, B05 et B06. Revue humaine de la couverture de confiance et du signal de reprise nécessaire.

## Planification et contrôle

v202planification, qa_planification, 12 h 27–29. Contrôle préalable controle.py code 0, prochain numéro 007. Un seul rédacteur pour les deux nouveaux prompts. Aucune modification du plan figé, des tâches antérieures, du code ou des tests. Seules autres écritures du coordinateur dans le registre et cette édition.

- B06 → création 007, première intervention recommandée, fix_outillage et qa_robustesse.
- B05 → création 008 après 007, fix_outillage et qa_statique, un seul lot pour les 53 occurrences.
- Réemploi de 006 pour la comparaison finale mutualisée avec 008. La disponibilité initiale B02 est rétablie.
- B01 → réemploi de 003 après 002 terminée et 006, story_realisation et qa_trace.

Contrôle strict controle.py --strict code 0, ordre 007 → 008 → 006 → 003, prochain numéro 009. La commande python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 057 (0) voit 006 et 007 disponibles et trie 006 → 003 → 007 → 008. La priorité opérationnelle de 007 puis 008 avant revalidation de 006 est à appliquer par le coordinateur. Le prompt 006 figé ne porte pas cette dépendance. Préserver la condition de confiance de 003. Aucune tâche exécutée.

Reprise ciblée sur mandat explicite seulement après vérification des prérequis, `$validation-workflow-fr story 057 base b10e1de avec corrections fiche docs/stories/057/validation/20261224-122129-b10e1de/B06.md`.

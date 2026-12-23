# Story 025 — NO GO

Audit du 22 décembre 2026, story/025-ci dans .worktrees/025. Base commune 8661456 = HEAD 8661456772fb0cf324223c83443c0154e36165ee. Diff index et travail suivi vides. Onze fichiers ci/ non suivis, documents de story et cycle 001. Premier audit. Aucun changement étranger détecté.

- Cause stable : ci.recovery.untracked-probes
- Cause stable : ci.recovery.timeout-reset
- Cause stable : ci.quality.inspection-unavailable

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | à corriger | story_realisation | — | Plafonds après incident |
| [B02](B02.md) | P1 | à corriger | story_realisation | [B01](B01.md) | Budget de reprise sur le même état persistant |
| [M01](M01.md) | P2 | à confirmer | story_realisation | — | Arrêt du banc |
| [Q01](Q01.md) | P1 | contrôle bloqué | fix_outillage | [B02](B02.md), [M01](M01.md) | Inspection finale après changements |

## Critères et couverture

| Critère obligatoire | Risque et oracle | Preuve ci/test_ci.py et résultat |
|---|---|---|
| C1 | Exemple externe, démarrage puis arrêt hors ligne | watch_and_stop_when_repository_is_offline, status vide, stop et processus à 0. Exemple utilisé par measure. Installation depuis sources sans paquet |
| C2 | Une ligne par clé autorisée et aucune exécution interdite | concurrent_admission_and_saturation, 12 demandes, une admission. exact_ref_and_read_only_git, historique vide et fichiers identiques. Cas de lecture dégradée et compactée verts |
| C3 | Reprise durable, parent et réautorisation | two_commits_and_linked_retry_across_processes, recover_and_reauthorize, stop_and_restart_after_interruption verts. Exécuteur simulé, reprise physique non garantie B01 |
| C4 | Détection, saturation, durée | CI-1 nominal vert, accelerated_expiry à 1 s et timeout_removes_only_the_named_probe verts. Échec de garantie B01 et B02. M01 à confirmer |
| C5 | Lecture seule sans cockpit, aucun secret | Tests de refus et témoin fsmonitor intacts. runner.py:23-33, SHA seul, image figée, réseau coupé, aucun montage. Sonde réelle autonome sans appel cockpit, état des autres processus hôte non attesté |

## Diagnostics sur cette révision locale

| Outil et périmètre depuis la racine | Commande ou méthode | Sortie | Erreurs / avertissements | Preuve |
|---|---|---|---|---|
| Git 2.45.1.windows.1 | git diff --check | 0 | 0 / 0 | Suivi uniquement. Code, commentaires et tests nouveaux relus en anglais |
| Python 3.13.7 | python -m compileall -q ci | 0 | 0 / 0 | Aucune sortie |
| unittest même Python | python -m unittest discover -s ci -v | 0 | 0 / 0 | 13 réussis, aucun ignoré, 6,667 s |
| Docker 29.9.2 Windows | python -m ci measure | 0 | 0 / 0 | [Relevé expurgé](mesures.json), huit passed |
| JetBrains Project_Default.xml | get_file_problems ci/runner.py errorsOnly=false | indisponible | inconnus, faibles compris | Fichier introuvable par le connecteur, six processus idea64 observés, aucun fermé. Q01 |

Premier essai en bac restreint en échec 1 (temporaires Windows et accès Docker refusés). Reprise autorisée sur dépôt synthétique. Pas de packaging, de lint Python configuré identifié ou de dépendance tierce Python. UI non applicable, CLI locale sans API, consommateur Java ou React, rendu graphique ni navigation web. Gradle, ESLint et Playwright hors impact.

## Mesures et conception

| CI-1 après échauffement | Attendu | Observé |
|---|---|---|
| Deux branches, 3 séries, pas 2 s | maximum <60 s | 1,522 / 1,724 / 1,721 s, échauffement 1,941 s |
| Docker 64 Mio, 0,5 CPU par sonde | 1 par branche, 2 global, <1800 s | pic des intervalles SQLite 2, 0,310 à 0,406 s à chaud. Aucun ci-probe- visible avant ou après. Limites en reprise ci-dessus |
| Intégrité et confidentialité | zéro perte, doublon, exécution interdite, secret exposé | 8 identifiants distincts sur 8 attendus, refus testés et diagnostics expurgés. Pointes intermédiaires hors échantillon entre deux lectures |

Le moteur Python/SQLite évite un service hébergé et reporte la reprise sur le coordinateur. SOLID et DRY, lecture Git, file et sonde séparées, runner substituable à interface étroite dans serve, autorisation centralisée dans Config.allows. La file dépend directement de SQLite et la sonde de Docker, leur frontière perd identité et échéance (B01, B02). KISS et YAGNI, boucle simple sans abstraction de build anticipée. Aucune migration métier ni régression de client existant. Surveiller recoveries, états de nettoyage, délai d’admission et croissance de history en mémoire proportionnelle à la file. Arbitrer avec l’équipe la portée des pointes éphémères avant extension du suivi.

## Traçabilité, gouvernance et synthèse

Le 22 décembre, [registre](../../cycles/001/missions.json) contrôlé par python tools/workflow.py --missions docs/stories/025/cycles/001/missions.json, sortie 0. v025001, depuis 16 h 13. Registre initialement sérialisé avec un tableau imbriqué, corrigé et validé avant lancement. Vague 1 v25metier vers 16 h 14, vague 2 v25robustesse vers 16 h 15, vague 6 v25governance puis v25synthese vers 16 h 17, chacun en contexte vierge, lecture seule moins de deux minutes, Git et PowerShell. Autres profils du registre traités par le coordinateur en passes locales de moins de cinq minutes par rôle, capacité partagée. Pas de vague corrective. Modèles et coûts non relevés.

Trace locale, mêmes empreintes SHA-256 des onze fichiers avant et après essais, aucun cycle précédent à rapprocher. Gouvernance indépendante, auteurs et relecteurs distincts, reprise unique consommée, aucun dépassement relevé. Faire rapprocher les débuts consignés à 15 h 58 et 15 h 59 dans le reçu et le suivi de réalisation. Isolation effective et coûts antérieurs non vérifiables. Synthèse indépendante défavorable confirmée par le coordinateur sur C3, C4 et Q01. Aucune correction, seuls registre, dossier et planification documentaire concernés.

### Reçu des passes locales

| Début local approximatif | Profils qa_ du registre, durée par groupe | Contrôle, moyens et résultat |
|---|---|---|
| 16 h 14 | perimetre, 1 min | Git et fichiers hors index, chaîne CLI → lecture → SQLite → sonde |
| 16 h 15 | architecture, regression, securite, performance, 1 min | Lecture des sources, autorisation et isolation, coûts et réserves ci-dessus |
| 16 h 15 | couverture, 1 min | Assertions de 13 tests, absence de scénario Docker survivant |
| 16 h 15 | statique, execution, nonfunctional, 2 min | Compilation, connecteur IDE, tests, simulation et CI-1 selon tableau |
| 16 h 17 | trace, 1 min | Comparaison des empreintes et critères figés du cycle 001 |

Aucune écriture produit par ces passes. Caches Python locaux et données jetables uniquement. Le modèle et les coûts des passes ne sont pas exposés dans les preuves du dépôt. Les lectures locales ne constituent pas une seconde revue indépendante. Fichiers effectivement écrits par la coordination dans le cycle et son audit, missions.json, index.md, B01.md, B02.md, M01.md, Q01.md et mesures.json.

## Conversion après verdict

v25planification en contexte vierge, 16 h 19 à 16 h 21, moins de trois minutes. Création des quatre prompts task-002.md à task-005.md sous story/, aucun réemploi et aucune résolution. B01 → 002 disponible en premier, B02 → 003 après 002, M01 → 004 disponible, Q01 → 005 après 003 et 004, en attente d’un environnement JetBrains couvrant la révision finale. Ordre prévu 002, 003, 004, 005. Le plan du dépôt refuse qa_correction comme auteur, d’où story_realisation pour le moteur Python sans spécialiste dédié.

Contrôle initial par python .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index, prochain numéro 002. Vérification avec --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 025. Ne pas exécuter les tâches dans cet audit.

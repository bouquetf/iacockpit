# Story 025 - NO GO

22 décembre 2026, audit complet de story/025-ci dans .worktrees/025. Base commune 8661456 et HEAD 8661456772fb0cf324223c83443c0154e36165ee. git diff --cached, git diff et git diff 8661456 vides. git status --short --untracked-files=all donne initialement 47 fichiers, les onze de ci/ et 36 documents de story. Aucun changement étranger identifié. Le SHA seul ne décrit pas le produit audité.

- Cause stable : ci.recovery.orphan-expiry
- Cause stable : ci.quality.inspection-unavailable
- Cause stable : ci.cli.stop-reset-race

La reprise laisse une sonde orpheline active au-delà de son échéance sans signalement ni nettoyage. L'inspection IDE reste bloquée indépendamment de ce défaut. L'arrêt CLI concurrent au démarrage a été perdu sur deux processus avec une barrière contrôlée.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P1 | à corriger | story_realisation | - | Traiter à échéance une sonde orpheline encore présente |
| [M02](M02.md) | P2 | à corriger | story_realisation | [B03](B03.md) | Préserver un arrêt concurrent à l'initialisation sur les mêmes fichiers |
| [Q01](Q01.md) | P1 | contrôle bloqué | fix_outillage | [B03](B03.md), [M02](M02.md) | Inspecter le contenu final dans un projet indexé |

## Critères et couverture

| Critère | Risque et attendu | Résultat et preuves dans ci/test_ci.py |
|---|---|---|
| C1 | Exemple externe sans secret et arrêt hors ligne | watch et stop après initialisation vérifiés ligne 109. Échec pendant la prise de possession M02. Installation depuis sources sans paquet |
| C2 | Une admission automatique par triplet, aucune exécution interdite | Lignes 130-221, 251. Cas exact, lecture dégradée, deux SHA, 12 demandes concurrentes et saturation réussis |
| C3 | File persistante, relance liée et réautorisation | Lignes 187-250 et 534. Historique préservé, mais progression bloquée si la sonde survit B03 |
| C4 | Détection, durée et concurrence bornées | Nominal CI-1 réussi. Lignes 271-347 et 374-555. Après interruption et au-delà de deadline, échec B03 |
| C5 | Lecture seule hors cockpit, séparation des configurations | Lignes 130 et 251, fsmonitor intact. source.py:38-53 et runner.py:64-69, SHA seul, image figée, réseau coupé sans montage. Banc autonome, état de tous les processus hôte non attesté |

[Audit précédent](../20261222-1618-8661456/index.md) rapproché des [reçus 002](../../cycles/002/task-002.md), [003](../../cycles/002/task-003.md) et [004](../../cycles/002/task-004.md). B01 résolu pour les plafonds, réservation conservée et séparation create/start, tests lignes 374-514. B02 résolu pour le renouvellement du budget, début et échéance conservés, reliquat de 1 puis 0,25 s et aucun lancement à 1800 s, lignes 271-303 et 515. B03 concerne la phase avant réattribution. M01 reproduit puis résolu sur le banc, verrou avant série et annulation locale, garde de 8 s sans sonde active, lignes 66-108. M02 concerne le signal persistant de la CLI. Q01 reste ouverte.

## Diagnostics de la révision locale

[Reçu 005](../../cycles/002/task-005.md) et contrôles i4 repris sans répétition des suites, après comparaison SHA-256 de build/validation/ide025/hashes.txt aux onze fichiers ci/ et au profil. Douze concordances, résultats du connecteur identiques à l'empreinte du reçu. Depuis la racine Windows sur le contenu local décrit en tête.

| Outil et périmètre | Commande ou méthode | Sortie | Erreurs / avertissements | Preuve et statut |
|---|---|---|---|---|
| Git 2.45.1.windows.1 | git diff --check | 0 | 0 / 0 | Suivi seulement. Code, commentaires et tests en anglais |
| Python 3.13.7 | python -m compileall -q ci | 0 | 0 / inconnus | a5, compilation réussie |
| unittest même Python | python -m unittest discover -s ci -v | 0 | 0 / inconnus | 25 réussis sur 25, i4 en 10,355 s et a5 |
| Docker Linux local, version du cycle inconnue | python -m ci measure | 0 | 0 / inconnus | i4 et a5, huit passed chacun |
| Python 3.13.7 SQLite | python -B avec horloge et moteur simulés | 0 | 0 / 0 | Reproduction réussie de B03 et M02, comportement en échec. Bases v1 et v2 rouvertes deux fois en v3, parent, début et réservation conservés |
| JetBrains, version et activation du profil Project_Default.xml inconnues | get_file_problems errorsOnly=false | indisponible | inconnus, faibles compris | 9 chemins relatifs introuvables. Par chemins absolus, 32 erreurs, 3 avertissements et 83 faibles indicatifs. [Q01](Q01.md) |

Premier essai SQLite sur disque en bac Windows refusé, sortie 1. Dossier temporaire build/validation/tmpqlv_e3u_ potentiellement résiduel. Reprise autorisée sur base jetable, sortie 0. Aucun accès à l'IDE utilisateur pendant cette validation. Pas de packaging ou lint Python configuré identifié. UI non applicable, CLI sans consommateur web, API ni modification du cockpit. Gradle, ESLint et Playwright hors impact.

## Mesures et conception

| CI-1, dépôt synthétique avec un échauffement puis trois paires | Seuil | Résultat |
|---|---|---|
| Détection au pas de 2 s | maximum <60 s | i4 maximum rapporté 1,966 s et a5 à chaud 1,579 s. Dispersion individuelle non conservée dans ces reçus |
| Deux sondes de 64 Mio et 0,5 CPU chacune | 1 par branche et 2 global, 1800 s | Pic 2 des intervalles SQLite, sans mesure directe des conteneurs. Expiration accélérée à 1 s. B03 en reprise |
| Intégrité et confidentialité | aucune perte, aucun doublon automatique, lancement interdit ni secret exposé | Aucun écart constaté sur les huit tentatives du banc et tests de refus. Aucun résidu Docker rapporté. Diagnostics Docker supprimés, garder les chemins de status privés |

SOLID, la CLI délègue à un service avec exécuteur substituable. La file dépend aussi de la lecture Git et du contrôle Docker, dont les tests doivent remplacer le point d'appel séparément. Les résultats actuels de l'exécuteur respectent le contrat mais tout nouvel état incertain devrait conserver la réservation. DRY, Config.allows centralise l'autorisation, le plafond 2 est répété dans service.py et queue_db.py. KISS et YAGNI, les verrous, réservations et échéances répondent aux interruptions sans anticiper le build de #026.

Hors critères du banc, étudier à grande échelle la mémoire de history et des longues lignes packed-refs, le coût des scans par branche et les attentes Docker synchrones en mode dégradé. Ajouter à terme une régression v2 vers v3 sur le JSON et des assertions sur les options Docker. Surveiller âge de file, échéances dépassées, reprises et réservations persistantes. Une pointe remplacée entre deux lectures reste hors observation. L'équipe doit examiner les diagnostics SQL dans un projet indexé.

## Traçabilité et mandats

[Registre](../../cycles/002/missions.json) du 22 décembre, python tools/workflow.py --missions docs/stories/025/cycles/002/missions.json vérifié avant les délégations et le verdict, sortie 0. v2 coordonne depuis 16 h 51. Chaque profil qa_ ci-dessous a son contexte vierge et son identifiant v2 suivi du nom de spécialité. Durées approximatives par groupe. Modèles et coûts non relevés.

| Début | Profils | Durée | Outils et résultat |
|---|---|---|---|
| 16 h 51 | perimetre, metier | 2 min | Git et lecture, carte CLI vers Git, SQLite et Docker, alerte C4 |
| 16 h 53 | robustesse, architecture | 2 min | Python SQLite en mémoire et lecture, B03 et M02, conception ci-dessus |
| 16 h 54 | securite, performance puis regression | 2 min | Lecture, SQLite synthétique, migrations v1 et v2, réserves exploratoires |
| 16 h 56 | couverture | 1 min | Lecture des assertions, lacunes B03 et M02 |
| 16 h 57 | statique, execution puis nonfunctional | 2 min | PowerShell, Python et reçus i4 et a5, contrôles et limites ci-dessus |
| 16 h 59 | trace, governance | 2 min | Git, empreintes et registre, causes rapprochées et mandats respectés |
| 17 h 00 | synthese | 2 min | Relecture des critères, preuves et risques |

Trace indépendante, passage de 13 à 25 tests, huit sondes lors de chaque cycle, B03 et M02 distincts des causes antérieures. Une création Docker tardive peut laisser un conteneur inerte. Gouvernance indépendante, aucune violation observée, auteurs et contrôleurs distincts, reprise unique sur 002, dernier cycle. Les horaires individuels, la concurrence effective et les coûts ne sont pas vérifiables à partir des seuls fichiers. Aucun changement produit, aucune vague 5. Les seules écritures documentaires de v2 sont le registre, cet index, trois fiches et le [relevé des empreintes](hashes.txt). Les bases des simulations ont été créées sous build/validation.

Synthèse indépendante et décision du coordinateur concordantes sur le NO GO. B03 invalide CI-1 en reprise, M02 limite C1 et Q01 empêche la conclusion qualité. La mesure a5 est retenue pour le nominal. Décision d'intégration à l'équipe.

## Conversion après verdict

v2planification, contexte vierge de 17 h 01 à 17 h 03, moins de trois minutes. Le premier contrôle signalait le prérequis B03 manquant de Q01. B03 donne 006 créée après 003 terminée, M02 donne 007 créée après 006. Ces deux tâches sont attribuées à story_realisation avec relecture qa_robustesse pour le moteur Python sans spécialiste dédié. Q01 réutilise 005 pour fix_outillage et qa_statique. Seuls son lien de fiche et ses dépendances ont changé. Elle suit 003, 004, 006 et 007 et nécessite une instance correctement indexée.

Ordre 006, 007, 005. Seule 006 est disponible. Aucune exécution, aucune nouvelle boucle. Pas d'exemple HTTP pour cette CLI. Contrôles de planification réussis avec python .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index avec --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 025, sorties 0.

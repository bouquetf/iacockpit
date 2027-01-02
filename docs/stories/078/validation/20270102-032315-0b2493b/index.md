# Story 078 — GO avec réserves

Le 2 janvier 2027, cycle 001, tentative 1/2, politique `errors-v1`. Audit indépendant v78 sur arbre local de `story/078-human-decisions`, base et HEAD `0b2493b945706af7f170961b643a3b4b122c9057`. Les treize fichiers suivis modifiés et la story ont été examinés avant indexation. Réserves facultatives sur la couverture IDE et la visibilité des fichiers temporaires. Le coordinateur a ensuite confirmé hors bac à sable que le répertoire temporaire en question était vide.

## Critères et preuves

| Critère | Résultat et vérification |
|---|---|
| Enchaînement | Étape 2 de story-loop-fr et étape 3 de story-workflow-en cohérentes. Une tâche réussie et relue laisse avancer, sauf revue pas à pas ou recette requise. |
| Reprise | `test_mandate_allows_one_explicit_continuation_after_delivery` et les refus associés couvrent la transmission, la cible, la story, les prompts, l’index et le budget. Les deux écarts de r78 ont été reproduits puis corrigés. |
| Compatibilité | `test_user_choice_is_bound_to_the_last_report` et `test_policy_changes_only_when_opening_a_cycle` préservent les anciens plans. Le plan distingue `approvedAfter` et `continuedAfter`. |
| Livraison | Les étapes 3 à 5 de l’orchestrateur, la procédure de livraison et le profil de bilan respectent la portée demandée. La préparation locale ne permet aucun push. Jenkins, revue, fusion, retrait distant et déploiement conservent leurs contrôles. |

Le coordinateur vérifie la transmission réelle et le sens des corrections. Le planificateur contrôle uniquement les pièces locales. La séparation entre analyse des arguments, inventaire et reprise limite le couplage. La lecture des pièces et les contrôles d’index sont mutualisés. Le budget reste explicite sans nouvelle dépendance. Revue SOLID, DRY, KISS et YAGNI sans anomalie bloquante.

## Diagnostics et limites

Python 3.13.7, JDK 25. Aucun changement Java, web, interface, persistance ou paquet. Les diagnostics applicatifs et mesures UI ne concernent pas ce diff. Les passes internes de v78 ont partagé un contexte distinct de l’auteur et du relecteur. Elles ne constituent pas des avis indépendants supplémentaires.

| Contrôle | Résultat |
|---|---|
| Compilation Python en mémoire de la base et des deux fichiers locaux, alertes activées | Code 0, zéro erreur et zéro avertissement dans les deux états |
| `git diff --check HEAD`, plan de cycle et contrôle des missions | Codes 0, 26 skills, 40 profils, tâche terminée |
| Analyse des options et lecture TOML par v78 | Trois commandes valides acceptées, trois combinaisons refusées. Profil contrôlé avec et sans mandat |
| Tests sur disque et dépôt temporaire | 25 + 7 + 6 tests réussis, codes 0, assertions relues par v78 |
| JetBrains Project Default | Ciblage du worktree non confirmé. Erreurs, avertissements et alertes faibles inconnus. Facultatif sous errors-v1 |

[Commandes et résultats](../../cycles/001/task-001.md). Empreintes SHA-256 des fichiers contrôlés sur disque dans le dossier scripts du cycle

- `cycle.py` — `078f0bd9c883fc0e4d216b4d17de65b5b906476011935e5c231b38d8fea1dcdb`
- `test_cycle.py` — `741613587ac224d71cbed352461c6afabfb8bec7b5657760d8797aa3e48d1440`

Aucune fiche ouverte. Aucun accord de fusion ni résultat Jenkins déduit de cet audit.

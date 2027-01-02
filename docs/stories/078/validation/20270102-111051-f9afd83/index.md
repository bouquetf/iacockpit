# Story 078 · GO avec réserves

Audit du 2 janvier 2027 sur `story/078-human-decisions`. Base `7eb046a211fc0f2674dcd114ddeaa2eb078c19ea`, HEAD `f9afd83d032b77124f09e7c2004862e5ee0abd73` avec corrections locales et fichiers de story non suivis. Cycle 002, première tentative, politique `errors-v1`. Réserve facultative sur la couverture IDE.

## Résultats

| Critère | Observation |
|---|---|
| C1 · Continuité | L’étape 2 de story-loop-fr et le parcours anglais enchaînent les tâches après relecture. La recette requise ou le suivi pas à pas restent prioritaires. Contrôle documentaire sans simulation du dialogue. |
| C2 · Correction bornée | Les tests de mandat contrôlent cible, périmètre, transmission, audit et plafond. Huit dérives HTTP sont désormais refusées sans créer de plan. La restauration des octets permet la reprise. La validation du sens des corrections incombe au coordinateur. |
| C3 · Compatibilité | Les tests d’inventaire historique vérifient la reprise manuelle. Le plan différencie `continuedAfter` et `approvedAfter`. Le second cycle interrompu a repris sans réécriture du plan. |
| C4 · Livraison | L’orchestrateur et la procédure de livraison vérifient la demande initiale. La fusion, le retrait distant et le déploiement conservent leurs décisions distinctes. Les tests de classement passent. |

La [matrice des 13 exigences](../../non-fonctionnel.md) et le [reçu 002](../../cycles/002/task-002.md) établissent les méthodes, les résultats et les empreintes des scripts. Les 31 tests de boucle, 8 du workflow et 6 de classement ainsi que deux scénarios Git ont été réutilisés à empreintes identiques. Les suites de livraison de W7 et les contrôles C6 et C7 portent sur le futur commit publié. La tentative `60fd25ca` ne les remplace pas.

## Passes indépendantes

Les trois missions ont commencé entre 11 h 10 et 11 h 11, heure locale, et ont transmis leurs constats avant 11 h 14. Lecture seule et aucun fichier modifié. Modèles et coûts non communiqués.

- v782 (story_validation) a rapproché la story et le diff, les assertions et les procédures. Les passes de conception, de régression, de robustesse, de couverture, de diagnostics et de synthèse ont partagé ce contexte indépendant de l’auteur et du relecteur. Ses 250 comparaisons en mémoire pour trois tâches ont produit les 6 admissions et les 244 refus attendus. La séparation entre inventaire et comparaison évite de répéter la règle, sans dépendance supplémentaire. Voir aussi la revue SOLID, DRY, KISS et YAGNI dans le reçu.
- t782 (qa_trace) a confirmé les 13 liens et les empreintes. Huit dérives acceptées sur HEAD ont été reproduites puis refusées sur disque, huit restaurations acceptées, 20 autres comparaisons conformes. Le premier cycle traitait déjà la dérive des entrées. La correction étend le contrôle aux pièces HTTP.
- g782 (qa_governance) a vérifié la séparation des missions, le mandat et le budget. Aucun dépassement relevé. Le coordinateur a vérifié que le répertoire temporaire inaccessible dans le bac à sable était vide et non suivi.

## Diagnostics

Python 3.13.7 et JDK 25. Compilation en mémoire sur les trois états sans erreur ni avertissement, profil TOML valide. Contrôles de missions, plan et `git diff --check 7eb046a` réussis, deux avis de conversion de fins de ligne. 27 skills et 42 profils. Les deux tâches sont terminées. Inspection JetBrains non confirmée. Aucun changement de parcours applicatif ou de charge de service justifiant une recette UI ou une mesure de performance du produit.

Aucune anomalie ouverte, aucune fiche ou tâche supplémentaire. Cette conclusion locale ne vaut ni attestation de promotion ni accord de fusion.

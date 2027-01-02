# Story 064 — cycle 004 — GO avec réserves facultatives

Le 30 décembre 2026 de 02 h 38 à 03 h 01 environ jusqu’au verdict, soit 23 minutes sur 120. Tentative 2 sur 2. La [décision RENDRE_AVEC_RESERVES](resultat.json) attend un choix humain. Aucun blocage externe, aucune cause récurrente ouverte et aucun dépassement du budget.

## Résultat pour la restauration

Au [cycle 003](../003/bilan.md), 233 tests sur 234 réussissaient. Huit substitutions de type dans une même méthode provoquaient un faux succès. Le [blocage B05](../../validation/20261230-0229-a9f96ce/B05.md) est levé. Les huit cas et les omissions de champs obligatoires entraînent un refus explicite avant création du volume ou du conteneur, même avec référence recalculée. La copie, la référence et le témoin restent intacts.

Les deux tâches du [plan](plan.json) sont terminées, dans cet ordre.

- [008](task-008.md), P1, fix_backend puis qa_robustesse. Le stockage vérifie métadonnées, pièces et catalogue. Le lecteur PostgreSQL contrôle schéma et instantané avant création. Format 1 et signatures conservés. Les deux provenances valides, Compose et paquet promu, réussissent sur doubles. Un écart de contenu de structure valide peut nécessiter la comparaison avec la base chargée. Les vérifications après redémarrage restent actives.
- [006](task-006.md), story_realisation puis story_relecture. Revalidation sans changement supplémentaire. Les douze méthodes initiales sont conservées et deux ajoutées en 008. Les reçus, interruptions et nettoyages ciblés restent couverts. Les deux prompts ont été renommés à contenu identique.

Les tâches 001 à 005 et 007 étaient déjà terminées. B01 à B04 restent couverts. Aucune tâche nouvelle, ouverte ou reportée.

## Vérifications et reprises

Sur story/064, base a9f96ce, l’[audit indépendant](../../validation/20261230-0300-a9f96ce/index.md) confirme les cinq critères sur le candidat 9cecf5db, examiné en r31 puis réservé en r32. Les [preuves](preuves.json) proviennent des exécutions du coordinateur et ont été relues indépendamment.

| Contrôle frais | Résultat |
|---|---|
| Contrats, récupération, déploiement local | 14/14 en 3,756 s, 33/33 en 21,517 s, 16/16 en 0,586 s |
| Finale Python sans cache, 18 modules | 236/236 sans omission en 265,710 s de tests, 266,193 s écoulées. Les 63 tests ciblés sont inclus. |
| Recette PostgreSQL 17 et catalogue synthétiques | 39,861 s. Mutation concurrente bloquée, A vérifiée après redémarrage puis récupérée sans source après interruption de B. Accès en lecture et suppression refusés à TEST, témoin inchangé, inventaires Docker iac064 vides avant et après. |
| CPython errors-v1 | Aucune erreur ni alerte sur 36 puis 43 scripts. Comparaison en 4,254 s, durée complète de collecte inconnue. Compilation ciblée en 104 ms et contrôle du workflow en 302 ms. |

Après refus des ACL Windows, la relance autorisée reproduit les huit faux succès, soit 11/12. En r28, quatre erreurs sur deux méthodes ont révélé un double incomplet. Les revues ont repris intégralement en r29 après correction. La comparaison CPython a été suspendue pendant une évolution du registre puis reprise une fois après stabilisation. Le [suivi](suivi.md) et les [22 missions](missions.json) distinguent auteurs, relecteurs, audit et bilan. Aucun dépassement de mandat identifié. Le registre seul ne garantit pas l’isolation effective. Coûts inconnus.

Les 17 obligations produit et les règles W1 à W5 et W7 à W9 ont été rapprochées manuellement. Les exigences de refus, reprise et régression R4, R5 et Q9 sont satisfaites dans le périmètre vérifié. Les [mesures de capacité de 003](../003/mesures.json) restent historiques, avec un essai par taille et aucun seuil produit. Inspection JetBrains non mesurée. Java, UI, packaging, promotion et bascule réelle hors périmètre.

## Documentation et portée du verdict

Après le GO, le [guide fonctionnel](../../../../functional/064.md), le [journal sous « À paraître »](../../../../../CHANGELOG.md) et la [note durable](../../limites.md) précisent les refus et la reprise depuis une copie de confiance. Contrôle --check réussi, entrée unique et liens vérifiés.

En r33 b6e88a31, les 53 entrées applicatives et les 48 entrées qualité restent identiques à r32. Seule limites.md diffère parmi les 14 entrées de suivi. Le guide et le journal sont hors de ces 115 entrées. Relecture documentaire et contrôles de suivi renouvelés. La finale reste celle de r32. Aucun paquet livré.

## Réserves et décision

Aucune correction obligatoire. Les améliorations facultatives concernent les tests d’application arrêtée et de manque d’espace, les règles dupliquées d’exclusion et de liste des volumes et le suivi de la mémoire, du disque et des temps de blocage. Une création Docker tardive peut échapper au dernier inventaire. Huit répertoires temporaires Windows vides du premier essai ont été conservés après refus du retrait par la revue automatique pour préserver les traces. Aucun résidu Docker de recette.

Les copies restent en clair. Leur empreinte ne garantit pas leur provenance. Le port standard 8080 et la suspension des écritures externes du catalogue restent nécessaires. La remise en service relève de la story 065.

Arrêt sans livraison ni action Git en écriture. Choix demandé entre préparer la livraison de story/064 avec ces réserves et maintenir la pause. Une publication ultérieure implique une PR dédiée, Jenkins sur le SHA publié et un accord distinct avant fusion.

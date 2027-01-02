# Story 078 · GO avec réserves

Audit du 2 janvier 2027 sur `story/078-replay-4406f0e`. Base explicite `4406f0edffcdc851df7b02df3bf63981b093ad1e`, HEAD `73deea8bee785b36ffd0f71fcde8028a88496c13` avec cinq modifications suivies et cinq fichiers locaux supplémentaires. Cycle 004, tentative 1, politique `errors-v1`. Réserve facultative sur les inspections IDE.

| Critère | Observation |
|---|---|
| C1 · Continuité | Les procédures française et anglaise conservent les exceptions de recette et de suivi pas à pas. Lecture des consignes, sans simulation du dialogue. |
| C2 · Correction bornée | R103-01 et R103-02 sont reproduits sur HEAD. La version corrigée refuse les plans altérés après transmission et les bilans positifs sur une portée modifiée. Les refus ne laissent ni nouveau plan ni bilan positif. Le retour aux pièces d’origine rétablit la suite autorisée. La limite de deux tentatives reste inchangée. |
| C3 · Compatibilité | Le reformatage JSON est accepté. Les anciens résultats sans empreinte du plan exigent un accord ponctuel. La reprise manuelle ne transmet pas le mandat. |
| C4 · Livraison | Les décisions de fusion, retrait et déploiement restent distinctes. Les résultats de livraison liés à 73deea8 ne qualifient pas le correctif. |

Les [13 exigences](../../non-fonctionnel.md) sont reliées au [reçu 004](../../cycles/004/task-004.md). Empreintes concordantes. 42 tests de boucle, 8 du workflow et 6 de classement, six scénarios Git réels et trois variations de plan. Les contrôles de livraison de W7, C6 et C7 exigent le futur candidat publié.

## Passes indépendantes

Trois missions en lecture seule lancées à 12 h 25, heure locale. Aucun fichier modifié. Modèles et coûts non communiqués.

- g784 (qa_governance) confirme le mandat, la séparation des rôles et des écritures, le budget et les empreintes. Le registre ne prouve pas l’isolation effective à lui seul.
- t784 (qa_trace) a comparé neuf variantes par version en mémoire. Les quatre nouveaux tests détectent les écarts sur HEAD. Les 42 passent sur les fichiers corrigés. Le contrôle incomplet du périmètre initial relie les cycles 002, 003 et 004. Les nouveaux cas concernent le plan après transmission et les verdicts positifs.
- v784 (story_validation) a simulé 512 inventaires HTTP valides et 2 304 variations indues sur les exemples initiaux, toutes refusées. Une attente initiale de la sonde sur les clôtures futures a été corrigée en mémoire après vérification de la responsabilité du contrôle des tâches déjà terminées. Lecture des plans 001 à 004 et des trois anciens résultats réussie. Les passes métier, conception, régression, robustesse, sécurité, couverture, diagnostics, exécution et synthèse ont partagé ce contexte indépendant de l’auteur et du relecteur.

## Qualité et limites

Collecte et comparaisons séparées, transitions partagées, structures natives et aucune nouvelle dépendance. Six compilations en mémoire sur la base, HEAD et le disque sans erreur ni avertissement. Contrôles de missions, de plan et du diff réussis. Aucun changement de parcours applicatif ou de charge de service justifiant une recette UI ou une mesure de performance du produit pour cette vérification locale.

Aucune anomalie ouverte, aucune fiche ou tâche supplémentaire. Aucune décision de fusion ou de déploiement.

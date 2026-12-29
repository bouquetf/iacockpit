# Story 070 — Cycle 002 — NO GO

**PAUSE, tentative 2 sur 2.** Jenkins ne relance pas la validation quand une combinaison branche-cible redevient courante. Le refus d’attribuer un agent après expiration ou retrait d’une autorisation en file reste à démontrer. Enfin, après une perte de réponse à **Confirm Link**, le focus peut rester sur un bouton et rendre l’erreur difficile à repérer au clavier. Cet échec bloque la qualification concurrente.

Le [résultat](resultat.json) et l’[audit indépendant](../../validation/2026-12-28-2047-9a7b13e/index.md) concordent. Le [suivi](suivi.md) couvre environ **4 h 36**, le 28 décembre 2026 de 16 h 37 à 21 h 13. Les deux tentatives sont épuisées et B06 revient du [cycle 001](../001/bilan.md). Aucune dépendance externe n’impose la pause. Les reprises ciblées de 003 et 004 sont consommées.

## Valeur et réalisation

La [story](../../story.md) vise à qualifier séparément une branche combinée à sa cible exacte et le SHA intégré à master. Les deux jobs Jenkins ont produit des paquets distincts. Le reçu de branche a été refusé pour master et une panne de santé a laissé la TEST précédente intacte. Aucune promotion obsolète ni attribution indue observée. La promotion utilisait une approbation simulée. La révision intégrée provient d’un squash synthétique, sans rebase distinct.

Sur les trois tâches du [plan](plan.json), deux sont terminées. La tâche 001 était déjà close.

- [002](task-002.md) clôturée. B01 et B02 résolus sur les scénarios vérifiés. Le contrôleur date la réservation et la sortie effective du délai sur la même horloge. Après les 14 684 ms calculées au cycle précédent, la mesure directe donne 15 086 puis 15 087 ms, dans la fenêtre de 15 000 à moins de 25 000 ms. Jenkins distingue les motifs d’arrêt.
- [003](task-003.md) clôturée. B03 à B05 résolus sur les scénarios vérifiés. Les 12 décisions Git sont conformes contre quatre écarts au cycle 001. Master est accepté sans autociblage et une cible périmée est refusée dès la décision. Après reprise, Jenkins compare le reçu à une référence indépendante avant d’annoncer la qualification. M01 infirmé en simulation, avec un seul nettoyage au retour du réseau.
- [004](task-004.md) ouverte. B07 résolu par les guides et la vérification des commandes. La reprise synchronise les deux premiers agents avant la troisième demande. La simultanéité est désormais observée, mais B06 persiste en raison de l’échec UI B10. Aucun changement de source web ou de contrat applicatif.

## Vérification

Diff local de story/070, base et HEAD 9a7b13e6b45c4e80c31c3ef6788a1855d1164934. L’audit a rapproché les 58 entrées application et 29 entrées qualité du candidat 1a3ff2d5, révision 19. Seul le suivi change en révision 20. Les [revues](../../validation/2026-12-28-2047-9a7b13e/revues.md) comprennent une nouvelle sonde en mémoire sur B08, le contrôle des empreintes et les diagnostics du diff. L’audit réutilise les exécutions du cycle sans relancer la suite complète. Durée de la sonde inconnue.

| Exécutions du cycle, sans cumul | Résultat |
|---|---|
| 002, synchronisation, CI et cluster puis courtier | 56/56 en 342,936 s puis 83/83 en 43,037 s |
| 003 après reprise, services et scénario Jenkins | 162/162 en 276,698 s et 12 builds en 174,036 s |
| 004 après reprise, contrôles rapides puis ciblés | 61/61 en 42,279 s puis 2/2 en 57,939 s |
| Cluster et construction, qualification isolée | 26/26 en 3 186,184 s et 6/6 en 1 240,706 s |
| Navigateur, trois paquets isolés | 48/48 chacun en 70,254 s, 70,439 s et 70,869 s |
| Mesure de concurrence | 48/48, 48/48 puis 47/48 en 74,284 s, 74,978 s et 76,040 s |
| Diagnostic distinct sur le paquet combiné 0e011fff | Focus incorrect une fois sur 24 à 320 × 800. Alerte présente, focus sur un bouton à la quatrième observation. Cause technique inconnue |

Les six paquets ont chacun passé 15 audits axe sans violation ni contrôle incomplet. Les traces brutes ne sont pas conservées. Aucune certification WCAG. Les suites Java sous JDK 25, web et contrat ont réussi sur les trois paquets isolés. Les contrôles errors-v1 du diff CI sont favorables. Comparaison globale des quatre outils non certifiée et inspection IDE partielle. Les journaux détaillés figurent dans build/070/c2, dont 004bconcurrency.log, 004bqual-verified.json et focus-observations.json.

**Seuils non fonctionnels.** Deux exécutions simultanées au maximum observées et troisième départ après libération. Le marqueur de fin manque sur le build en échec, donc NFR-C-002/003 restent partiels. La fraîcheur des preuves reste incomplète pour 006/007. Les exigences 008/010/011 sont étayées par cinq archives lisibles hors ligne, aucun accès croisé et des inventaires identiques. Détection maximale de 2,086 s pour 60 s visées, admission à 2,214 s et cumul des étapes de 347,510 s pour 1 800 s. Ressources échantillonnées sous les repères, pics intermédiaires inconnus.

Les auteurs et relecteurs ont travaillé dans des contextes distincts. Le contrôle automatique a refusé une sélection susceptible d’utiliser Docker hors mandat. L’auteur a exécuté des contrôles ciblés et le coordinateur a pris en charge Docker. Aucun dépassement exécuté établi. Les écarts d’horaires des reçus ont été expliqués. Isolation effective et coûts non vérifiables.

## Reste à faire

Quatre obligations P1, dans l’ordre retenu par l’audit.

| Tâche | Responsable | Critère de sortie |
|---|---|---|
| [005](../../story/task-005-done.md), nouvelle, disponible | story_realisation | B08. À source fixe, A → B → B → A doit produire 1, 2, 2, 3 admissions cumulées au lieu de 1, 2, 2, 2, sans réactiver un ancien accord. |
| [006](../../story/task-006-done.md), nouvelle | story_realisation | B09 à confirmer. Tester retrait et expiration du ticket pendant l’attente et démontrer le refus avant attribution. Coordonner les tests de cluster avec 005. |
| [007](../../story/task-007-done.md), nouvelle | fix_accessibilite | B10. Après perte de réponse, placer le focus sur l’alerte, conserver la cible et permettre la reprise sans double modification. |
| [004](../../story/task-004-done.md), réutilisée après 003 et 005 à 007 | story_realisation | B06. Rapprocher les octets web corrigés et les tests avec le candidat synthétique et son manifeste, puis qualifier les deux jobs et les trois paquets concurrents avec toutes les fins observées. |

**Conditions de reprise.** La qualification actuelle part de HEAD. Après 007, elle devra intégrer les modifications web locales et leur comparaison statique ciblée. Un simple rejeu sur HEAD ne prouverait pas la correction. Une revue humaine et des preuves indépendantes restent nécessaires avant toute promotion réelle.

Le suivi du coût des scans et des attentes Jenkins peut être différé. Au-delà de 64 Kio, la console peut afficher un motif générique alors que l’archive conserve la cause. Aucune documentation fonctionnelle publiée sur ce NO GO. Aucun commit, envoi, déploiement personnel ou accord de livraison.

## Choix demandé

Maintenir la pause ou autoriser une nouvelle série sur story/070 à partir de la [tâche 005](../../story/task-005-done.md), avec revalidation complète après les corrections et sans livraison automatique ?

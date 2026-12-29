# Story 071 — Cycle 004 — GO avec réserves

Le [cycle 003](../003/bilan.md) attendait la recette sur le Jenkins permanent. Les [intégrations](integration.json) des PR 67 et 68, puis les accords distincts de bascule et de retrait, ont permis de lever ce blocage. L’[audit indépendant](../../validation/2026-12-29-163030-8eb77e1/index.md) confirme la [décision](resultat.json) de rendre le travail avec deux réserves facultatives.

Première tentative sur deux de la reprise autorisée. Une reprise ciblée de relecture a complété les preuves. L’audit a pris moins de dix minutes. La durée totale des opérations sur site n’a pas été mesurée. Aucun budget épuisé ni motif de pause restant.

## Résultat pour les utilisateurs

Les deux pipelines vérifient les branches et master sur le même Jenkins. L’ancien job master reste désactivé et ses 65 builds sont consultables. Ses sondes historiques ne qualifient aucun paquet TEST. Le registre est passé de v4 à v7.

La [tâche 002](task-002.md), seule tâche du [plan](plan.json), clôt J04. La tâche 001 et J01 à J03 étaient déjà traités. Aucune tâche ouverte, nouvelle ou reportée. Ce cycle ajoute les preuves et la documentation sans changer le code produit.

## Vérifications sur 8eb77e1

- Le [reçu permanent](receipt.json) confirme les succès de la branche nº 3 et de master nº 1, avec un TEST chacun. Chaque paquet a passé 45 cas navigateur et 13 contrôles axe. Le témoin rouge nº 4 échoue à Java sans promotion.
- Les [mesures](measurements.json) indiquent 202 à 573 ms de détection depuis la reprise du lanceur. Le délai depuis la modification Git reste inconnu. Les builds durent moins de huit minutes pour un plafond de trente. Sur cinq intervalles, deux builds au maximum, un seul par branche et par agent. Douze échantillons ne permettent pas de conclure sur l’isolation continue ou la saturation.
- Après recréation, 70 tentatives, aucune double admission observée, file vide, un observateur, aucun exécuteur sur le contrôleur et un par agent. Les 27 [volumes retirés](retirement.json) correspondent exactement au périmètre approuvé. Le [contrôle de repos](final.json) et la [vérification après relance](closing-check.json) ont réussi.
- Les 52 tests de surveillance et synchronisation ont réussi en 45,094 s. L’audit réutilise 27 tests de migration et de cluster en 180,264 s sur un arbre identique au master intégré et les 91 contrôles du cycle 003. Les suites se recouvrent.
- La synthèse automatique attendait un autre candidat. La comparaison ciblée des quatre diagnostics sur les arbres identiques a confirmé zéro erreur et 28 avertissements Java inchangés. Aucun export IDE récent. Pas de modification d’interface.

Le [registre](missions.json) distingue réalisation, relecture, audit et bilan. Cinq avis spécialisés sont indépendants. Les autres passes partagent le contexte de l’auditeur. Le coordinateur a revu les mandats et les conclusions, sans dépassement établi. L’auditeur a utilisé les reçus expurgés. Les coûts ne sont pas disponibles.

## Deux réserves facultatives

1. Les [témoins](witnesses.json) établissent la stabilité des ressources tierces pendant la bascule et pendant le retrait. Le redémarrage intermédiaire a arrêté trois conteneurs personnels. La conservation individuelle pendant ce redémarrage et le contenu du volume personnel ne sont pas vérifiés. Prévoir un inventaire par ressource avant et après redémarrage. Les deux TEST ont retrouvé leurs paquets avec des bases temporaires vides.
2. La variation de l’empreinte XML du job historique reste inexpliquée. Le script, les 65 builds et leurs journaux sont inchangés. Conserver un relevé des modifications de configuration lors de la prochaine opération.

Le [guide](../../../../functional/071.md) et le [journal des changements](../../../../../CHANGELOG.md) sont vérifiés. Le [suivi](suivi.md) consigne les contrôles. La publication du cycle attend une décision de livraison. L’archivage par complete_stories.py intervient après intégration du verdict dans master.

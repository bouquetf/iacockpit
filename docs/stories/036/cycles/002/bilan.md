# Story 036 · Cycle 002 · GO avec réserves facultatives

Tentative 2 sur 2, environ 28 minutes le 30 décembre 2026 à partir de 00 h 49 CET. [Décision](resultat.json) RENDRE_AVEC_RESERVES. Aucun écart de mandat, reprise corrective, blocage externe, récurrence ni dépassement de budget.

Les deux preuves qui manquaient au [cycle 001](../001/bilan.md) sont acquises. Seul InstructionJourneyTest.java a évolué dans le code. Aucun défaut produit révélé. Le service interne prépare les consignes autorisées et restitue la révision initiale. Conserver les objets Git approuvés. Le raccordement à la session d’agent relève de #037.

- [002](task-002.md) · B01 et NFR-R-003. Deux demandes simultanées divergentes donnent un succès, un conflit 409 et une seule trace fidèle au gagnant. Le rejeu conserve l’ordre et les documents.
- [003](task-003.md) · B02 et NFR-R-004. Après une indisponibilité simulée puis le retour du dépôt, la reprise retrouve le contexte intégral de A malgré le passage à B, sans nouvelle trace.

L’[audit indépendant](../../validation/20261230-0100-a9f96ce/index.md) valide trois critères et 23 obligations sur story/036, base a9f96ce, candidat local 8130eba2. Chaque incrément a réussi 32 tests rapides et un parcours ciblé. La suite finale fraîche inclut ces cas. 217 tests réussis sans omission en 153 s, 42 tâches Gradle sous Java 25, PostgreSQL 17 jetable arrêté, frontières et paquet conformes. Quatre comparaisons errors-v1 sans régression face à la référence conservée de 001. Les 28 avertissements Vert.x sont communs aux deux versions.

Aucune tâche ouverte ou créée. Tests supplémentaires à 16 et 17 références et sur les modes Git de profile.yaml facultatifs. Pas de mesure de latence ou d’inspection IDE. Surveiller les attentes du verrou projet et la fermeture du pool en cas de blocage. Pas de parcours graphique ni de session réelle.

[Guide fonctionnel](../../../../functional/036.md) et [changelog](../../../../../CHANGELOG.md) vérifiés après verdict. Aucune livraison engagée. Attendre la décision humaine pour une éventuelle préparation de livraison vers master avec ces réserves. Jenkins et l’accord de fusion restent distincts.

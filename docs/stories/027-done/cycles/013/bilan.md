# Story 027 — cycle 013 — GO avec réserves

Le 27 décembre 2026, première tentative sur deux, de 09 h 08 à 10 h 44 environ. [Décision RENDRE_AVEC_RESERVES](resultat.json) après [audit indépendant](../../validation/2026-12-27-1044-97325e7/index.md). Aucune cause de pause, aucune reprise corrective. La restitution Unicode de la sonde complémentaire a nécessité de rejouer cette sonde.

## Ce qui a changé

Le [cycle 012](../012/bilan.md) était bloqué avant la construction. Le nouveau runner contrôle les neuf fichiers de la révision publiée du workflow et rejette l’ancienne empreinte. Les sous-réseaux réservés dans 10.233.12.0/24 ont permis de tester la copie figée sans modifier le Jenkins permanent ni supprimer des ressources voisines. Aucune modification du produit ou des tests suivis pendant ce cycle.

Le relecteur peut désormais identifier le paquet testé avec la cible et comprendre les décisions de promotion. Un refus de sauvegarde laisse la saisie disponible et rend le focus à Save Project sauf déplacement volontaire. La [tâche 003](../../story/task-003-done.md), seule ouverte au départ, est terminée. Les neuf autres étaient déjà terminées. Aucun nouveau constat, aucune tâche créée ou reportée. Les sept critères de la story ont été examinés dans l’index. Les cases du document source sont conservées.

## Preuves

Le [reçu](task-003.md) donne les commandes, les durées, les empreintes et le détail des résultats. Sur story/027-evidence, base 97325e7 et travail local, le build jetable main 2 a combiné fc241ac avec 56ad8c7 en 270e4ce. Paquet a3463a94…c3428. Durée Jenkins de 375 028 ms. La [matrice](matrice.md) couvre les 40 exigences. Les 16 profils QA ont examiné les résultats en contextes indépendants sans relancer les campagnes. Aucun dépassement déclaré dans le [suivi](suivi.md).

- B03 levé. 47 cas Playwright, 14 audits axe sans violation ni incomplet et 10 essais de reprise sur les mêmes octets. Contraste minimal de 5,0017 pour 1 contre 4,5 exigé.
- B04 levé. Rejet du cycle, de la dépendance interdite, de l’accès direct et d’une erreur ESLint apparue en combinaison. Aucun diagnostic dans les huit exports des quatre outils sur les révisions retenues.
- B05 levé. Promotion bloquée sans revue puis PASS après contrôle indépendant. Quatre essais d’altération ou de déplacement rejetés. Trois demandes sur deux branches, maximum une par branche et deux au total. Détection entre 66 et 118 ms. Aucun résidu observé pour les 70 préfixes.
- Suite des six modules CI réussie, 149 tests sans omission en 45 min 53 s, avec image historique pour les scénarios historiques. La première sonde rapporte notamment 72 tests d’outillage, 16 de boucle et 140 Java. La combinaison retenue rapporte 80 tests web. Les passages ne sont pas additionnés.

## Réserves et restitution

Le pic CPU échantillonné de 4,08 cœurs sur review dépasse la recommandation de 4 sur un intervalle sans saturation détectée. L’attente du build review est indisponible car le démarrage a précédé l’accusé. L’inspection IDE, le zoom natif et la stabilisation de la sonde complémentaire restent facultatifs. Aucune attestation vocale requise.

Le [guide fonctionnel](../../../../functional/027.md) et le [changelog](../../../../../CHANGELOG.md) sont vérifiés. Les ajouts documentaires suivent la qualification. Aucun envoi de l’implémentation, aucun déploiement ni fusion. La livraison reste à décider séparément. Elle nécessitera une PR dédiée, Jenkins sur la pointe distante exacte et un nouvel accord avant fusion.

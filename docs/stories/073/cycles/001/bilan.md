# Story 073 · Cycle 001 · GO avec réserves facultatives

**RENDRE_AVEC_RESERVES** pour le rejeu hors ligne. [Résultat](resultat.json) et [audit indépendant](../../validation/2026-12-30-0205-89fad75/index.md). Aucun build ni paquet réel qualifié. Aucun accord de livraison.

## Ce qui change

La [reproduction avant modification](avant.md) montre que deux scénarios à un seul build pouvaient obtenir PASS avec des compteurs seuls. La [tâche 001](../../story/task-001-done.md), seule tâche P0 du [plan](plan.json), est terminée. Les critères CA1 à CA4 et les [22 obligations](../../non-fonctionnel.md) ont été rapprochés des preuves. Aucun report ni fiche ouverte.

La revue et le lecteur hors ligne rejouent les observations versionnées. L’hôte contrôle la liaison à l’installation, au registre, à la fenêtre Jenkins et au candidat exact, y compris le paquet. L’export conserve la pièce de collecte séparée. Une mesure absente ou partielle bloque la décision. Une violation mesurée et déclarée de façon cohérente entraîne FAIL. Les originaux restent intacts.

La première relecture a révélé deux P1. Des témoins successifs pouvaient se partager les trois rôles et le SHA demandé de l’export pouvait diverger. La seule reprise autorisée a corrigé ces deux cas et complété la liste d’archivage P2. La seconde relecture est favorable. Voir le [reçu](task-001.md).

## Preuves et limites

Sur story/073 à 89fad759fe369b34ad3121edf3e6ff9b9779124c, environ 34 minutes sur 120 le 30 décembre 2026, audit compris. Premier et unique cycle demandé. [Conception](../../conception.md), [registre préalable](../../preparation/missions.json), [missions](missions.json) et [suivi](suivi.md). Les copies figées conservent leurs liens relatifs d’origine. Utiliser les documents liés ici depuis la story. Contextes distincts, aucun écart de périmètre constaté, coûts et isolation effective non mesurés.

Python 3.13.7, JDK 25.0.5.1 disponible. Compilation de huit fichiers en base, dix dans le candidat, zéro erreur ou avertissement. L’audit a réutilisé 28 tests synthétiques réussis, dont 9 du contrat, 13 du lecteur et 6 de qualification sur doubles. Pas d’empreinte individuelle des six tests sur fonctions inchangées. Durées par suite inconnues. Après des refus de permissions Windows, le lecteur a été testé hors bac avec autorisation et doubles locaux. Sorties synthétiques temporaires retirées. Aucun accès aux services, aux attestations ou aux autres espaces. Les tests qui écrivent dans Git, même temporairement, ne sont pas exécutés. IDE non vérifié, Java, web et UI hors périmètre.

Pics par branche et au total, [1/2 admis, 2/2 refusé](plafond.md). Après audit, [1/3 refusé](pic-global.md) à code inchangé. Les limites mémoire et /tmp sont inchangées, avec refus dès l’égalité. La réserve P3 porte sur la pérennisation des sondes dans unittest. Les treize chemins des auteurs conservent l’empreinte de l’audit avec le tri PowerShell Sort-Object -Unique.

## Décisions à prendre

- Pour la clôture documentaire, préparer avant exécution une nouvelle tentative du candidat exact avec la même branche témoin autorisée sur les trois rôles. Vérifier les originaux, la surveillance hôte et moteur et faire approuver le nouveau dossier. Un arbre identique ne transfère aucun verdict. Les scénarios master 11 et PR 78 build 7 restent bloqués en l’absence de ces preuves.
- La collecte physique reste sous la responsabilité du collecteur de confiance. Le rejeu ne vérifie pas lui-même l’exhaustivité des témoins ni les pics entre relevés. Tout essai réel requiert un mandat distinct.
- Deux antériorités W9 du lecteur personnel restent séparées de la promotion. Sa règle de cible Git est incompatible avec un master sans cible. Il lit le brouillon entier avant le contrôle des 4 Mio. Arbitrer leur traitement hors de ce cycle.

[Guide fonctionnel](../../../../functional/073.md) et [changelog](../../../../../CHANGELOG.md) vérifiés. Changements locaux non indexés. Pause à l’issue du mandat. Décider séparément de la suite, sans publication, fusion ou déploiement implicite.

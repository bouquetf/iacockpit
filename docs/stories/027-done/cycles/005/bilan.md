# Story 027 — cycle 005 — NO GO, PAUSE

Le 25 décembre 2026 de 18 h 26 à 21 h 38, environ 3 h 12 jusqu’à la décision, estimées sur le [suivi](suivi.md). Tentative 1 sur 2, une reprise ciblée par correction. Le [résultat](resultat.json) confirme le blocage externe, budget encore disponible. La couverture IntelliJ insuffisante se répète. La décision sur le même paquet combiné manque. Aucun geste manuel demandé à cette étape.

## Ce qui a changé

Par rapport au [cycle 004](../004/bilan.md), l’[audit indépendant](../../validation/2026-12-25-2134-97325e7/index.md) confirme deux corrections sur les paquets synthétiques.

- [005](task-005.md) terminée, B07. React attend la disponibilité de Save Project après refus et de Edit Project après succès. Le brouillon et les déplacements volontaires sont respectés. PATCH et protection contre le double envoi inchangés. Sur 16 refus retardés, 16 pertes avant correction puis 16 retours corrects. Les 16 reprises après succès passent aussi.
- [006](task-006.md) terminée, B08. Les résultats vérifiés restent consultables après démontage même si le premier ou le dernier échoue. Le lot reste refusé et les mesures manquantes sont signalées.
- [004](task-004.md) bloquée, [003](task-003.md) suspendue. La tâche 007 est issue de l’audit après le [plan figé](plan.json).

## Ce que les essais établissent

Branche story/027-evidence, base et HEAD 97325e7bd8df14c89da8e64073d6458e58071605. Les 28 fichiers produit et guide incluent huit ajouts CI non suivis. Le coordinateur a exécuté les suites sur des environnements isolés, l’audit a réutilisé les reçus. Révisions synthétiques successives 04899cdb puis ae27119b. Aucune qualification distante de livraison. [Missions](missions.json) contrôlées, aucun écart de périmètre établi. Les horaires agrégés limitent le contrôle par intervention.

Trois cas ciblés rouges puis 11/11 verts. 80 tests web en 5,86 s, typage et lint verts. 90 tests Python en 2543,853 s et 52 en 240,221 s, incluant la suite runner déjà exécutée séparément. Compteurs Java et sauts non ventilés.

- N1 — Séparation vérifiée sur les paires observées. La sonde seule ne prouve pas l’identité distincte de chaque base. Quatre lots relus à 80 et 120 colonnes. Refus de substitution antérieurs conservés. Inventaire Docker des ressources d’essai vide après les exécutions.
- N2 — Javac, Checkstyle, TypeScript et ESLint verts. IntelliJ couvre 444/460 puis 467/483, gravités grammaticales et stylistiques sans correspondance validée. Les 104 alertes faibles, 25 avertissements et 12 erreurs SQL supplémentaires sont provisoires. Examiner le dialecte PostgreSQL appliqué au registre SQLite et les variables Python affectées dans des boucles. Code 2, pending, wait sans jeton. Trois refus architecturaux historiques sur quatre attendus. Les documents postérieurs imposent des empreintes fraîches.
- N3 — Cinq exécutions vertes de 005, puis six paquets sains de 006 avec 47 parcours et 14 contrôles axe chacun. Sur l’état d’erreur, 16 mesures supplémentaires de contraste indéterminées. Aucune certification d’accessibilité.
- N4 — Deux lots sains puis deux injections refusées, trois bilans chacun. Détection 51–154 ms, admission 63–188 ms, phases cumulées 222–356 s sous 30 minutes. Une exécution par branche au plus et deux au total sur les lots sains. Fin manquante sur les injections, pics entre relevés inconnus.

## Choix de reprise

1. [007 P1](../../story/task-007-done.md), fix_outillage et qa_statique. Reproduire R03 avec un accusé postérieur au démarrage de l’agent. Les horodatages Jenkins observés ne démontrent pas ce risque. Corriger si confirmé, préserver trois bilans et un pic de deux, maintenir tous les refus légitimes.
2. [004 P0](../../story/task-004-done.md), mêmes rôles après 007. Obtenir de nouvelles preuves sur les 16 chemins, les plugins, l’indexation et les gravités avant de renouveler les cinq paires. Exiger zéro attente et zéro régression. Ne pas répéter à l’identique.
3. [003 P0](../../story/task-003-done.md), story_realisation et qa_nonfunctional après 004. Terminer les témoins et refus automatiques sur le paquet combiné et vérifier la décision B04. Tout à la fin, [revue indépendante](../003/validation-manuelle.md) B03 sur ce build précis, zoom natif 200 %, lecteur d’écran, clavier, focus, contraste et résultats axe indéterminés. Vérifier les preuves et authentifier la décision B05.

Simplification des imports et mutualisation de seuils différables. Aucune publication fonctionnelle, aucun commit ni livraison. Le workflow story-loop-fr impose de transmettre ce bilan et d’attendre le choix entre reprise automatique par 007 sur la même branche et maintien de la pause.

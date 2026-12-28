# Story 028 · Cycle 004 · GO avec réserves

Sur story/028 à 0745fbc, l’[audit indépendant](../../validation/2026-12-27-2231-0745fbc/index.md) lève B03 du [cycle 003](../003/bilan.md). Le [résultat](resultat.json) indique INCOHERENCE. La [005](../../story/task-005-done.md) est terminée. La [002](../../story/task-002-done.md) reste ouverte et obligatoire. Aucun nouveau constat à corriger. Voir le [suivi détaillé](suivi.md), les [missions](missions.json) et le [reçu](task-005.md).

## Comportement observé

Après deux décisions indépendantes approuvées, le watcher a installé chaque paquet Jenkins exact sans reconstruction. Les pièces invalides ont été refusées, les relectures simultanées après activation n’ont pas créé de doublons. Les deux instances ont conservé leurs projets séparés après arrêt du producteur. Les instances et le Jenkins jetables ont été retirés. Aucun changement de l’application personnelle.

Les premiers essais ont exposé une surveillance incomplète puis l’absence du bandeau de version dans le montage synthétique. Le montage final vérifie les deux fichiers locaux requis. Les trois builds se recouvrent au maximum à deux, un par branche. Les 123 relevés ne montrent pas de saturation. Les pics entre relevés restent inconnus. Durées individuelles non attestées.

Le dossier couvre 106 tests Python et, par paquet retenu, 141 tests Java, 80 web, 47 cas Chromium et 14 audits axe. Les quatre comparaisons errors-v1 passent avec 28 avertissements Vert.x informatifs. La preuve navigateur du tableau de suivi et les contrôles HTTP après arrêt proviennent de montages complémentaires. Une réponse lente et continue et la dépendance de la sonde au balisage restent des risques à explorer.

## Décision nécessaire

Autoriser une revue de clôture de 002 par qa_securite après contrôle des droits, des liens TEST et du runtime. Compléter uniquement les preuves manquantes sous la responsabilité de story_realisation. À défaut, maintenir la story en pause. Aucune clôture de la story, publication fonctionnelle, fusion ou installation personnelle à ce stade.

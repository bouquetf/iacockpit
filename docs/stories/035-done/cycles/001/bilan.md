# Story 035 · Cycle 001 · NO GO

Première tentative sur deux, branche story/035 à 0178e43 avec changements locaux. Durée totale non attestée. [Audit](../../validation/2026-12-27-2149-0178e43/index.md) · [Résultat](resultat.json) · [Suivi](suivi.md) · [Missions](missions.json).

## Résultat

Le catalogue Git, les formulaires et la passerelle permettent de sélectionner un profil facultatif et de confirmer un changement. La reprise a corrigé cinq erreurs de lint et renforcé les contrôles côté serveur. Le démarrage de Quarkus échoue sur le mappage Hibernate de la nouvelle colonne JSON. L’application Docker quitte aussi avant le parcours réel. Sa cause reste à identifier.

13 JUnit rejoués dans un rapport distinct et 2 Vitest réussis. Les 57 tests web supplémentaires sont antérieurs à la reprise. Le test d’intégration des droits et du rejeu a échoué au démarrage. La persistance des deux rôles et de la bonne version n’est pas démontrée.

Les auteurs et les relecteurs ont travaillé dans des contextes séparés. Les passes locales de validation partagent un contexte, complétées par trois avis indépendants. La comparaison complète errors-v1 reste à établir. Aucun commit ni déploiement. Documentation fonctionnelle différée jusqu’à validation positive.

## Choix de reprise

La tâche 001 reste ouverte après sa reprise unique. Quatre fiches ont été converties en tâches 002 à 005. Priorité P1 dès la [tâche 002](../../story/task-002-done.md). fix_backend doit rétablir le démarrage et le test des droits. Vérifier ensuite les migrations et le redémarrage en 003, le clavier et axe en 004, les diagnostics comparatifs en 005.

Recommandation CONTINUER sous réserve d’une décision explicite pour le second cycle. Sinon maintenir la pause. Aucun lancement automatique.

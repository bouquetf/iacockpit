# Story 058 · Cycle 007 · GO avec réserves

Tentative 1 sur story/058, base 8da62e5. L’[audit](../../validation/2026-12-29-1845-8da62e5/index.md) confirme la [décision](resultat.json) RENDRE_AVEC_RESERVES pour l’outillage manuel. Environ treize minutes de coordination de la validation, durée totale inconnue. Les cinq tâches sont terminées. Aucune nouvelle fiche obligatoire.

Le blocage du [cycle 006](../006/bilan.md) est levé sur témoins. Le contributeur peut préparer les deux versions sans toucher à ses modifications locales, faire examiner les pièces puis contrôler ce qui est réellement indexé.

- [002](task-002.md). Sept exports Java historiques concordent et le doublon du huitième est rejeté. Le doublon existe dans le XML natif. Sa cause interne exacte reste inconnue. Sur les 24 passages chronométrés avec un processeur visible par la JVM, les positions restent stables. Aucun seuil de délai approuvé.
- [003](task-003.md). Les [huit vérifications](index-verified.json) sur pièces réelles et approbation d’essai confirment la détection d’une erreur HTML indexée malgré la correction sur disque. Après correction des renommages et du contrôle JDK, blocage en 703 ms, réemploi en 476 ms, hors production des pièces.

Les [contrôles finaux](suivi.md) totalisent 184 tests outils et 16 de workflow, soit 237,6 s cumulées. Les preuves Windows proviennent du cycle 005. Sept contextes de lecture ont été réutilisés pour le delta. Le contrôle strict après clôture confirme un ordre vide. Les [instructions techniques](../../../../guides/workflow.md#vérifier-manuellement-lindex-avant-commit), le [guide fonctionnel](../../../../functional/058.md) et les [nouveautés](../../../../../CHANGELOG.md) sont disponibles.

Avant activation réelle, vérifier indépendamment les droits, la provenance des pièces et la couverture des plugins. Conserver les compléments IntelliJ et l’attente sur preuve manquante. Les tentatives de connexion de Qodana ont été bloquées pendant les essais. Aucun hook installé, commit, lancement Jenkins ou déploiement. La publication éventuelle exige une décision distincte.

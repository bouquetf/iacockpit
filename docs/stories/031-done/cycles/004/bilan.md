# Story 031 — cycle 004 — NO GO

Tentative 1 sur 2, le 24 décembre 2026. Le [résultat](resultat.json) recommande CONTINUER et exige la décision de l’utilisateur. Environ 25 minutes de la reprise à la décision, dont neuf minutes d’[audit](../../validation/2026-12-24-1431-ea3d284/index.md). Pas de pause technique ni de budget épuisé. La branche story/031-gateway a été contrôlée sur ea3d284 avec son incrément local.

## Valeur et architecture

La passerelle vérifie les droits sur les alias et protège les données du propriétaire. La révision, le résultat, l’audit et l’événement sont validés ensemble. Un rejeu autorisé restitue le résultat sans double écriture. En panne, l’utilisateur conserve son brouillon. La politique de gateway et les identifiants de foundation restent séparés des routes. La projection SQL du propriétaire dans Action couple encore la lecture à la table des projets.

Les 39 chemins produit correspondent au [cycle précédent](../003/bilan.md). Le [plan](plan.json) applique regressions-v1. Parmi les 20 avertissements déjà connus sur le périmètre, 14 sont historiques et six propres à la story. Aucun défaut métier associé démontré.

## Vérifié

- [003](task-003.md) clôturée. B01 levé après intégration du correctif React de 026. Sous Node 22.20.0, les 76 tests Vitest passent en 3,21 s sans les 32 avertissements act. Les six cas ProjectList conservent leurs assertions sur API simulée. Typage et lint réussis en 1,76 et 1,54 s.
- [004](task-004.md) ouverte. L’inspection TypeScript isolée aboutit après un premier dépassement de délai. 33 analyses nouvelles et cinq preuves réutilisées couvrent les 38 fichiers présents, avec un retrait vérifié. Sur Java, six avertissements nouveaux, aucun aggravé, 50 inchangés et deux résolus. B03 à B05 restent clos.
- Sur entrées inchangées, réemploi des 140 tests Java, du build, du contrat et du paquet. Sur PostgreSQL 17 vide puis migré, dix courses par état avec une écriture et un refus 412, un audit et un événement sans doublon. Les 41 parcours Chromium et six rapports axe sans violation sont également repris.

## Limites

Certaines revues partagent le contexte du validateur faute de créneaux. Jenkins et le plugin PowerShell spécialisé ne sont pas attestés. Restent à explorer la tabulation complète après panne, le focus et axe sur la réponse 503. Pas de gain de latence démontré. Guide et changelog différés sur NO GO.

## Décision demandée

Autoriser un cycle limité aux P1 ou mettre en pause. Traiter la [projection du propriétaire](../../story/task-008-done.md), les [quatre espions de test](../../story/task-009-done.md), puis [l’injection CDI](../../story/task-010-done.md) avec fix_backend et relecture qa_statique. Relancer ensuite la [comparaison finale](../../story/task-004-done.md) avec fix_outillage et qa_statique sur la base effective. Attendre une analyse complète sans diagnostic nouveau ou aggravé, sans exclusion ni perte d’assertion. Aucune livraison sur ce verdict.

# Story 040 · Cycle 002 · GO avec réserves

**Décision RENDRE_AVEC_RESERVES.** Les deux réserves de test du [cycle 001](../001/bilan.md) sont levées. Deux demandes identiques lancées ensemble créent un seul brouillon. Le client TypeScript conserve les données des formats 039 et 040. Seules l’inspection IntelliJ et la comparaison binaire des paquets restent facultatives.

Tentative 1 sur 2 de la reprise autorisée le 30 décembre 2026. Session ouverte à 00 h 44, cycle de 00 h 45 à 01 h 04, soit environ 19 minutes jusqu’au verdict. Aucune reprise de code, cause récurrente, dépendance bloquante ou limite de temps atteinte. Le [résultat](resultat.json) ne signale aucun motif de pause. Arrêt après ce cycle unique conformément au mandat.

## Valeur et réalisation

La [tâche 002](../../story/task-002-done.md), seule tâche du [plan](plan.json), est terminée sans échec ni report. Elle complète la tâche 001 par des tests. L’API, le client généré, le stockage et les écrans restent inchangés.

- Les quatre convertisseurs préservent le format 039 sans relations et le format 040 avec identifiants, minimum zéro, maximum absent ou borné et exemples.
- Deux créations identiques avec la même clé renvoient deux réponses 201 identiques. SQL confirme un brouillon conforme à la réponse, une clé, une trace et un événement. Deux contenus distincts conservent les réponses 201 et 409.
- La recette confirme qu’après un refus pour deux entretiens avec un maximum de un, l’utilisateur peut corriger ce maximum à deux, conserver sa clé et relire le brouillon. Une cible inconnue ou inaccessible entraîne le même refus sans écriture.

## Vérifications

Candidat local fa9ecb95 avant renommage du prompt, empreinte applicative a5eac983, branche story/040, base a9f96ce. L’[audit complet](../../validation/2026-12-30-0104-a9f96ce/index.md) a relu sans relance les [preuves fraîches de 002](task-002.md). Le protocole et la référence isolée des diagnostics proviennent de 001.

| Contrôles | Résultats | Durée |
|---|---|---|
| Vitest ciblé | 2 formats réussis | 1,05 s |
| Java ciblé | 22 validations et 2 tests de frontières réussis | 73,9 s |
| PostgreSQL 17 | 12 tests de ressource et 22 de passerelle réussis | 28,5 s |
| Playwright API | 1 parcours réussi | 1,44 s |
| Finale Java sous JDK 25 | 218 tests dans 26 suites, contre 217 en 001 | 121,8 s |
| Finale Vitest | 101 tests dans 14 fichiers, contre 99 en 001 | 7,85 s pour Vitest, 8,8 s pour la commande |
| Client et diagnostics | 81 fichiers identiques, quatre comparaisons errors-v1 conformes | Non isolée |

Les finales incluent les tests ciblés. Aucun échec ni omission signalé. Le premier lancement ciblé d’esbuild a été refusé avant exécution puis relancé avec autorisation. Les trois critères et les 23 exigences applicables, dont les six reprises par 002, sont satisfaits. Aucun nouveau diagnostic de source, dépassement de mandat ou de budget relevé. Aucun seuil de charge ou de latence prescrit. L’auteur, le relecteur et les lecteurs de l’audit ont travaillé dans des contextes distincts. Le coordinateur a exécuté les intégrations et la finale, un lecteur indépendant a contrôlé les rapports. Inventaire Docker iac040 vide à la fin.

## Reste à faire et limites

Aucune correction obligatoire, anomalie nouvelle, persistante ou à revérifier. Aucune tâche créée ou réemployée par l’audit. Les deux réserves restantes sont facultatives, sans responsable affecté. L’inspection IntelliJ n’a pas été exécutée. La recette et la finale partagent le même schéma et les mêmes sources. L’identité binaire des paquets reste à établir avant de revendiquer leur équivalence.

Le départ commun des requêtes ne mesure pas le chevauchement des transactions SQL. La perte d’une réponse après validation, le réseau dégradé et le retour à un ancien lecteur sur une base historique restent hors des preuves. Les contrôles visuels sont sans objet. Consulter les [limites et exemples de retours](../../limites.md).

## Documentation fonctionnelle

Le [suivi](suivi.md) confirme la vérification des liens du [guide du brouillon](../../../../functional/040.md), désormais relié aux limites d’utilisation. L’[entrée à paraître](../../../../../CHANGELOG.md) reste unique et inchangée pour ce cycle de tests. Son contrôle a réussi.

## Choix demandé

Souhaitez-vous préparer ultérieurement la livraison de story/040 vers master avec ces deux réserves facultatives ou faire une pause ? Aucune livraison autorisée à ce stade. Une PR dédiée, une validation Jenkins de la révision exacte et un nouvel accord avant fusion seraient nécessaires.

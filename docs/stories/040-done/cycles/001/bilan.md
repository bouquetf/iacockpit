# Story 040 · Cycle 001 · GO avec réserves

**Décision `RENDRE_AVEC_RESERVES`** — L’API permet de vérifier les relations d’un brouillon, de corriger un exemple puis de relire les liens enregistrés. Aucun défaut bloquant. Première validation, sans cycle antérieur à comparer.

Tentative 1 sur 2 le 30 décembre 2026. Environ 22 min du début du cycle à la décision, de 00 h 10 à 00 h 32, puis documentation vérifiée à 00 h 33. Session ouverte à 00 h 05. Aucune reprise après relecture, cause récurrente, dépendance bloquante ou limite de temps atteinte. Le [résultat](resultat.json) ne signale aucun motif de pause et demande une décision humaine.

## Valeur et réalisation

La [tâche 001](../../story/task-001-done.md), seule tâche du [plan](plan.json), est clôturée. Aucun échec ni report. Une candidature peut référencer deux entretiens fictifs. Si le maximum vaut un, le refus indique `relations[0].examples[0].targets`. Après correction à deux avec la même clé, le brouillon est créé puis relu avec ses exemples. Une cible inaccessible et une cible inconnue provoquent le même refus sans écriture.

Le serveur vérifie les bornes et les cibles distinctes par source, puis résout les noms des types du document en identifiants. Le client TypeScript reflète le contrat facultatif. Le stockage JSONB, les routes, les droits et le format 039 sans relations sont conservés. Aucun écran modifié, objet actif créé ou modèle publié.

## Vérifications

Candidat local `834f08e0` avant renommage des pièces de tâche, empreinte applicative `5f4d9203`, branche `story/040`, base `a9f96ce`. Les [preuves du cycle](task-001.md) ont été réutilisées par l’[audit](../../validation/2026-12-30-0031-a9f96ce/index.md) sans relance. Le [suivi](suivi.md) confirme que les entrées applicatives et de qualité sont restées identiques avant la documentation.

| Contrôles du cycle | Résultats | Durée |
|---|---|---|
| Java ciblé | 22 validations et 2 tests de frontières réussis | 73,5 s |
| Intégration PostgreSQL 17 | 11 tests de ressource et 22 de passerelle réussis | 27,1 s |
| Playwright API | 1 parcours réussi, du refus à la correction, puis relecture, rejeu et conflit | 1,22 s |
| Finale Java sous JDK 25 | 217 tests réussis dans 26 suites, ciblés inclus | 90,3 s |
| Finale Vitest | 99 tests réussis dans 13 fichiers | 7,8 s |
| Client et diagnostics | 81 fichiers reproduits sur 81, quatre comparaisons errors-v1 conformes | Non isolée |

Aucun échec final ni omission signalée. Les six erreurs de typage des données de test et l’adresse du premier schéma ont été corrigées avant gel. Les trois critères et les 23 exigences applicables sont couverts. Aucun nouveau diagnostic de source ni dépassement de mandat relevé. Aucun seuil de charge ou de latence prescrit. Certains profils de préparation ont partagé un contexte. Les lecteurs de l’audit avaient des contextes distincts. Le coordinateur a exécuté les intégrations et la finale, un lecteur indépendant a examiné les rapports. Un complément de suivi a été enregistré après lancement de l’intégration à la suite d’un échec d’écriture.

## Reste à faire et limites

Aucune correction obligatoire, anomalie nouvelle, persistante ou à revérifier. Aucune tâche créée ou réutilisée. Les contrôles visuels sont sans objet. L’inspection IDE, le délai réseau réel et le retour vers un ancien lecteur restent non vérifiés. La recette et la finale partagent les mêmes sources et le même schéma. L’identité binaire des paquets reste à établir avant toute revendication d’équivalence.

Deux compléments de faible priorité permettraient de vérifier les convertisseurs TypeScript 039 et 040 et de compter en base l’effet de deux créations identiques simultanées. Ces tests restent facultatifs, sans responsable affecté.

## Documentation fonctionnelle

Le [guide du brouillon](../../../../functional/040.md) et l’[entrée À paraître](../../../../../CHANGELOG.md) ont été vérifiés après décision favorable. Les liens réciproques et l’exemple JSON corrigé concordent avec la recette.

## Choix demandé

[Audit](../../validation/2026-12-30-0031-a9f96ce/index.md) · [Reçu de la tâche 001](task-001.md). Aucune tâche disponible.

Souhaitez-vous préparer ultérieurement la livraison de `story/040` vers `master` avec ces réserves, ouvrir un second cycle pour vérifier les conversions et l’effet unique de requêtes identiques simultanées, ou faire une pause ? La livraison nécessitera une PR dédiée, une validation Jenkins de la révision exacte et un nouvel accord avant fusion.

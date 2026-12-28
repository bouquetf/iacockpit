# Tâche #002 - Story #062 : Écarter une révision CI contradictoire

## Objectif
Conserver le candidat établi et son intégration. Écarter les contrôles et le lien contradictoires. Si les sources ne permettent pas de trancher, rendre le conflit indisponible sans proposer un essai.

## Contexte
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- NFR: NFR-C-006 NFR-R-002 NFR-R-005 NFR-Q-009
- [Story #062](../story.md) · C1, C3, C4 · [Fiche B01](../validation/2026-12-27-2149-0178e43/B01.md)
- Constats : B01
- Dépend de : Aucune
- Alignement sur [la conception](../conception.md) et [les contrôles](../qualite.md). La tâche 001 demeure ouverte pour le parcours global.

## Prompt
Sur mandat explicite, contrôler la révision et appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Aucun commit ni publication. Intervenir uniquement sur le collecteur Python et son test, en série avec les autres tâches. Préserver le contrat, la séparation des projets et les données existantes.

Sur #032, cycle 001, tentative 1, la collecte sans CI donne b89a066 intégré par 44cfc3a. Une CI PASSED indiquant la base 7fba426 avec URL conforme encore datée dans le futur remplace la révision, efface le verdict et réactive cet ancien essai. Reproduit en mémoire par audit062, corroborant second062. Le filtre Java valide alors la forme contre la révision déjà substituée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/tracking.py:93-117,166-177,241-284 | Vérifier puis corriger si confirmé | Écarter une révision CI contradictoire |
| tools/test_tracking.py | Compléter | Régression avec TrackingTest |

### Signatures / Structures
`select_candidate(journal, number, cycle, planned, local)`

### Tests à implémenter
Reconstituer une clôture fiable puis injecter pour la même tentative une CI contradictoire avec séquence supérieure, URL de test sur origine autorisée et expiration future. Rejouer en ordre inverse et avec doublon.

Conserver le candidat établi et son intégration. Écarter les contrôles et le lien contradictoires. Si les sources ne permettent pas de trancher, rendre le conflit indisponible sans proposer un essai.

Conserver une CI concordante, accepter une vraie tentative 2 et ignorer la réussite tardive de la première. Vérifier également l’expiration.

### Critère de fin - tests verts
Depuis la racine, Python 3.13 et JDK 25, lancer `python -B tools/test_tracking.py -v` puis `python -B tools/workflow.py --story 062`. Exiger les deux sorties 0, aucune régression ni omission. Joindre preuve du cas avant et après.

Faire relire indépendamment. Seul le coordinateur renomme en task-002-done.md après validation, sans désactiver de test.

### Documentation
Consigner les résultats, limites et empreintes au reçu du cycle. Aligner si nécessaire la description en tête de tools/tracking.py. Réserver le guide et le journal à la livraison.

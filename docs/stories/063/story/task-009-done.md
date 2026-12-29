# Tâche #009 - Story #063 : Qualifier le candidat final de la story 063

## Objectif
Une seule suite complète applicable est rattachée à la révision figée et réservée, avec rapports, codes, durées, inventaires avant/après, assertions métier et NFR vérifiés.

## Contexte
- NFR: NFR-C-006 NFR-C-007 NFR-W-007 NFR-W-008
- [Story 063](../story.md), C1 à C6, [fiche V02](../validation/2026-12-28-0157-0178e43/V02.md), [qualification](../qualite.md), [protocole](../non-fonctionnel.md)
- Constats : V02
- Dépend de : Tâche #007, Tâche #008
- Responsable : story_realisation
- Relecteur : qa_trace
- Priorité : P1

## Prompt
Sur mandat distinct, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, changement de branche ou service personnel. Les 17 empreintes CI correspondent. Les tests isolés ont réussi séparément. La révision 12 indique frozen=false, final_ready=false, full=false, runtime et publication manquants. Le statut indique ready=false et reserved=false. Une finale sur le candidat figé n’est pas établie.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| build/inputs-12.json et build/validation-plan/state.json en lecture seule, docs/guides/validation-locale.md:79–91 | Consulter uniquement | Qualifier le candidat final de la story 063 |

### Signatures / Structures
tools/validation_plan.py, clés reviewed, proofs, frozen, final_ready, revision et action. Préserver les contrats et la décision #027.

### Tests à implémenter
Depuis la racine, consulter le statut et le plan courant. Identifier avec le coordinateur les preuves applicables, y compris les familles manquantes. La famille publication ne confère aucun droit de publier. Réemployer les preuves permises réellement identiques. Faire produire les preuves absentes à partir des entrées au lancement. Après revue indépendante, laisser au coordinateur la synchronisation, le gel et la réservation de la nouvelle demande.
Une preuve absente ou remplacée empêche la qualification. Une révision obsolète ou un résultat join ne déclenche aucun deuxième lancement.

### Critère de fin - tests verts
Depuis la racine, `python -B tools/workflow.py --story 063` et `python -B tools/validation_plan.py --status`. Pour la demande courante validée par le coordinateur, consulter le [guide](../../../guides/validation-locale.md) et lancer `python -B tools/validation_plan.py demande.json` en remplaçant demande.json par le chemin reçu. Ne pas modifier le plan à la main. Le coordinateur réserve selon la révision exacte. Seul action=start autorise la suite finale complète sans cache. Inclure les commandes 007 et 008 sans doubler une exécution commune. Les sorties de plan seules ne prouvent pas le succès. Exiger codes 0, aucune omission. Fournir preuves expurgées et limites. Renommage en task-009-done.md réservé au coordinateur après validation indépendante.

### Documentation
Transmettre à story-docs après validation les limites de lecture de Build checks pour le guide du workflow en français. Aucune documentation fonctionnelle publiée pendant cette tâche.
# Tâche #003 — Story #057 — Transmettre un résumé et reprendre une seule fois

## Objectif
Livrer C1 à C4 de la [story](../story.md) avec preuve reproductible.

## Contexte
- Dépend de : Tâche #002, Tâche #006, Tâche #012
- Constats : B01
- [Revue B01 du cycle 005](../validation/20261224-163141-b059660/B01.md) après 012.
- [Fiche B01](../validation/20261224-021250-b10e1de/B01.md) — C3, contrôle bloqué. Reprise limitée à la revue sur attestation autorisée, sans modification ni sollicitation de Jenkins partagé.
- Prérequis de clôture : attester une unique exécution complète de confiance sans cache local sur le même candidat isolé. Rapprocher révision, empreintes, versions, contrôles et verdicts dans le reçu expurgé. Un échec de confiance prime. Refuser la promotion locale et les preuves incomplètes ou périmées. Garder 003 ouverte en absence de preuve valide, même si les suites et le mode --full réussissent.
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_trace
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Brancher les mesures et la recherche de preuves aux contrôles de validation. Sur attente inchangée, ne lancer aucune nouvelle mission. Rejouer le scénario initial et publier le comparatif par phase. Vérifier la couverture complète sur candidat isolé en coordination avec la CI.

### Fichiers concernés
tools/validation_summary.py, tools/test_validation_summary.py, règles de story-quality-fr et validation-workflow-fr, docs/guides/workflow.md. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Synthèse JSON v1 selon la conception. État de reprise persistant borné par la preuve et la révision. Rapports détaillés externes référencés.

### Tests à implémenter
Deux attentes puis arrivée de preuve, interruption et rejeu. Exiger une reprise, au moins un appel économisé sur rejeu identique, zéro divergence par rapport au contrôle complet et zéro secret. Tester le refus de livraison incomplète.

### Critère de fin - tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-003-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

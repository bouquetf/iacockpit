# Tâche #009 — Story #027 — Préparer les contrôles automatisés de 003

## Objectif
Lever les lacunes de couverture démontrées dans le [dernier audit](../validation/2026-12-26-0100-97325e7/index.md) sans attendre le paquet définitif. Tests synthétiques indépendants de la décision D01.

## Contexte
- P0, [story](../story.md) C1 C3 C5 C6, [qualité](../qualite.md), [mesures](../non-fonctionnel.md) N1 N3.
- Dépend de : Tâche #007
- Nécessaire pour : Tâche #003
- Responsable : story_realisation
- Relecteur : qa_nonfunctional

## Prompt
Lire AGENTS.md et CONTRIBUTING.md, JDK 25, anglais pour le code, commentaires et tests. Ajouter des tests ciblés sur copies isolées, sans modifier le produit ni le contrat ou les seuils du paquet. Préserver les travaux existants. Voir [B03](../validation/2026-12-26-0100-97325e7/B03.md), [B04](../validation/2026-12-26-0100-97325e7/B04.md), [B05](../validation/2026-12-26-0100-97325e7/B05.md).

### Fichiers concernés
web/tests/e2e/project-errors.test.ts et ci/test_broker.py uniquement.

### Signatures / Structures
Playwright sur application isolée avec données et API de projet simulées par interception exhaustive, sans mutation réelle. Unittest avec cas temporaires et lecteurs CI réels, Jenkins simulé. Ne jamais produire de décision effective.

### Tests à implémenter
À 320 px, première sauvegarde avec réponse 503 retenue jusqu’aux assertions sur attente, puis alerte, focus, description remplie et brouillon conservé, pas de débordement horizontal. Projet 412 avec GET réussi puis cas GET indisponible, aucun PATCH automatique, contrôler l’état attendu et la navigation. Vérifier le refus d’un export portant le SHA source au lieu du SHA combiné avec empreinte recalculée. Vérifier après nettoyage à 80 et 120 colonnes les bilans d’échec puis de correction, identifiants, verdicts, largeurs et absence de marqueur. Ne pas dupliquer une assertion déjà démontrée.

### Critère de fin - tests verts
Sur copie privée web, npm run check, npm run lint, npm run build puis Playwright Chromium project-errors.test.ts avec un worker et sans essai supplémentaire. Depuis la racine, python -B -m unittest ci.test_broker.PromotionTests et tous les nouveaux tests, python -B tools/workflow.py et git diff --check. Relecture indépendante. Signaler les limites des doubles.

### Documentation
Reçu des essais. Cette tâche ne qualifie ni le paquet ni l’IDE. Laisser les contrôles manuels en dernier.

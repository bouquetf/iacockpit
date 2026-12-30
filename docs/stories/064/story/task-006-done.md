# Tâche #006 - Story #064 : Contrats et incidents Docker

## Objectif
Vérifier sur les interfaces réelles la présence, les types, valeurs et cohérence des champs du manifeste et du reçu, nominaux et altérations isolées y compris avec empreintes recalculées. Simuler sans démon création tardive, réponse perdue, indisponibilité, préservation de témoins et nettoyage ciblé. Exiger les refus et diagnostics prévus, garder rouges les défauts produit.

## Contexte
- NFR: NFR-R-004 NFR-R-005 NFR-Q-009 NFR-S-004
- [Story #064](../story.md), CA1 à CA5, demande B après 002, alignement sur tools/test_recovery.py et recovery_drill.py
- Dépend de : Aucune
- Responsable : story_realisation
- Relecture : story_relecture

## Prompt
Créer tools/test_recovery_contracts.py uniquement, tests en anglais. Aucun changement produit, aucune assertion affaiblie, données synthétiques uniquement. Documenter les écarts dans le reçu.

### Critère de fin - tests verts
Depuis la racine, `python -B -m unittest discover -s tools -p test_recovery_contracts.py` et `python -B -m unittest discover -s tools -p test_recovery.py`. Aucun échec, retrait ni régression. Après revue et preuves, renommer en task-006-done.md. Pas d’API.

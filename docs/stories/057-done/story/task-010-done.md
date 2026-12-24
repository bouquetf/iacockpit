# Tâche #010 - Story #057 - Contrôles Python dans Jenkins

## Objectif
Lever le défaut de couverture C3 avant revue de [003](task-003-done.md). Voir [B01](../validation/20261224-155850-b059660/B01.md).

## Contexte
- Dépend de : Aucune
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_robustesse

## Prompt
Sur accord de reprise, exécuter dans quick les suites tools et .agents/skills/story-loop-fr/scripts avec Python 3.13.7 et Git dans un conteneur dédié sans réseau, sans cache, même archive Git. Exiger une collecte non vide et complète, refuser les échecs et publier les compteurs expurgés, version et durée vérifiables. Préserver la lecture des archives historiques #026. Documenter préparation et limites.

### Fichiers concernés
ci/isolation.py, ci/evidence.py, ci/python_checks.py, ci/test_python_checks.py, ci/test_broker.py, ci/README.md.

### Tests à implémenter
Succès, échec, preuve absente ou incohérente. Vérifier les suites Python, la CI unitaire et le passage réel sur Docker isolé.

### Critère de fin
Tests et revue indépendante favorables. Conserver 003 ouverte en attente du build complet de confiance.

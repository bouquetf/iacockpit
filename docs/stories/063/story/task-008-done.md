# Tâche #008 - Story #063 : Analyser les résultats axe indéterminés

## Objectif
Les six relevés sont explicites, y compris si aucun résultat n’est indéterminé. Zéro nouvelle violation et contraste minimal de 4,5 pour 1, navigation et retour préservés.

## Contexte
- NFR: NFR-A-011 NFR-Q-009
- [Story 063](../story.md), C1 à C5, [fiche A01](../validation/2026-12-28-0157-0178e43/A01.md), [qualification](../qualite.md), [protocole](../non-fonctionnel.md)
- Constats : A01
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_accessibilite
- Priorité : P1

## Prompt
Sur mandat distinct, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, changement de branche ou service personnel. Les six mesures axe 4.14.1 consignent violations, contraste et nombre de succès. Le champ incomplete n’est ni lu ni exporté. Les journaux build/suite3/candidate/{metadata,build}.log et recovery/history.log ne permettent pas de distinguer zéro résultat indéterminé d’une vérification manquante. Aucun défaut d’accessibilité déduit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/test_cluster.py:32–52,85–145 | Compléter les tests si nécessaire | Analyser les résultats axe indéterminés |

### Signatures / Structures
CHECKS_BROWSER, measure(page), visit(browser, width, keyboard). Préserver les contrats et la décision #027.

### Tests à implémenter
Examiner d’abord tout rapport brut autorisé du même candidat. À défaut, compléter la sonde de test pour relever nombre et identifiants de règles indéterminées par état sans exporter HTML, données privées ou jetons. Sur Jenkins jetable ouvrir Build checks des états métadonnées, interruption et échec à 320 et 1280 px. Examiner les règles indéterminées avec des assertions ciblées ou une observation documentée.
Une fixture avec une règle indéterminée est repérée et soumise à analyse sans être assimilée à une violation. Une violation avérée reste détectée.

### Critère de fin - tests verts
Depuis la racine, `python -B tools/workflow.py --story 063` et `python -B -m unittest ci.test_cluster.ClusterTests.test_real_cluster ci.test_build.BuildTests.test_cancelled_between_stages ci.test_build.BuildTests.test_build_checks_history`. Exécuter le scénario Jenkins uniquement après relecture et réservation isolée par le coordinateur. Mutualiser les scénarios communs sur la même révision. Conserver les assertions et témoins précédents. Exiger codes 0, aucune omission. Fournir preuves expurgées et limites. Renommage en task-008-done.md réservé au coordinateur après validation indépendante.

### Documentation
Transmettre à story-docs après validation les limites de lecture de Build checks pour le guide du workflow en français. Aucune documentation fonctionnelle publiée pendant cette tâche.
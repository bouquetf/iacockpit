# Tâche #003 - Story #063 : Distinguer interruption effective et étape jamais démarrée

## Objectif
Fonder le statut sur une preuve de démarrage et le motif d’arrêt. Distinguer annulation avant Java, pendant Java et indisponibilité sans annulation. Préserver les résultats partiels et le verdict #027.

## Contexte
- NFR: NFR-R-001 NFR-R-004 NFR-R-005 NFR-Q-009 NFR-C-008
- [Story 063](../story.md), C2, C5, [fiche B02](../validation/2026-12-27-2149-0178e43/B02.md)
- Constats : B02
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_regression
- Priorité : P1
- Aligné sur [la conception](../conception.md) et le [protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Sous JDK 25, écrire en anglais code, commentaires, tests et messages de commit. N’effectuer aucun commit ni publication. Préserver les travaux de la tâche 001. Procéder uniquement sur mandat distinct et sous relecture indépendante. Le test entre étapes retient la réponse quick avant toute soumission Java mais attend java - INTERRUPTED. La première pièce manquante est assimilée au travail interrompu. Une sonde Groovy ABORTED avec quick PASS donne Java INTERRUPTED sans archive puis BLOCKED avec une projection Java BLOCKED. La projection bloquée peut aussi venir de la perte de l’agent. Le modèle ne prouve pas quelle commande a démarré.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/jenkins/reports.groovy:72–98, ci/jenkins/report_test.groovy:66–72, ci/test_build.py:511–547, ci/broker.py:216–237 | Modifier si nécessaire | Distinguer interruption effective et étape jamais démarrée |

### Signatures / Structures
CheckSummary.create(run, fields), Lane.handle(request, stop). Conserver le manifeste #027 et la séparation entre observations et décision de promotion.

### Tests à implémenter
Reprendre les fixtures store et summarize de report_test.groovy. Vider pieces, définir ABORTED et stocker quick PASS seul, puis ajouter java BLOCKED. Comparer les lignes avec le scénario de test_cancelled_between_stages.
Tester séparément annulation entre étapes, annulation en cours avec et sans projection tardive, puis refus ordinaire. Ne jamais présenter comme exécutée une commande non soumise. Vérifier la cause, le blocage des étapes suivantes et la relance.

### Critère de fin - tests verts (obligatoire)
Depuis la racine sous JDK 25, exécuter `python -B -m unittest discover -s ci -t . -p "test*report*.py"`, `node --check ci/runner/collect.cjs` et `python -B tools/workflow.py --story 063`. Avec `$lib` pointant sur le dossier lib de Gradle 9.9.4, exécuter `java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy`. Exiger code 0, aucune omission et conserver les résultats expurgés.
Joindre la preuve du défaut puis du résultat, sans affaiblir ni supprimer de test. Livrer ensemble le changement et ses tests. Renommage en task-003-done.md réservé au coordinateur après validation et revue favorable.

### Documentation
Transmettre à story-docs les limites et le comportement de Build checks pour le guide du workflow en français après validation. Aucun changement de documentation fonctionnelle au stade de l’audit.
# Tâche 003 de la story 057

Révision b10e1de. Mandats et horaires dans missions.json et suivi.md. Contextes séparés, modèles non relevés. JDK 25. Tests Python hors bac pour les dossiers temporaires Windows.

a3 story_realisation, i3 qa_increment, r3 qa_trace puis a3b, i3b et r3b avec les mêmes rôles. Scripts tools/validation_summary.py et tools/test_validation_summary.py, règles de story-quality-fr et validation-workflow-fr, guide docs/guides/workflow.md. La synthèse compare les rapports #056 et conserve le résultat partiel expurgé sur attente persistante. Défauts initiaux reproduits par le compteur 2 au lieu de 1 et KeyError waiting. Après reprise, les deux attentes mixtes sont couvertes, aucune classification au rejeu inchangé, une seule reprise en présence de preuve. Le jeton ne donne pas droit à promotion.

Commandes finales de code 0 sous Python 3.13 et JDK 25

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools` (36 tests)
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` (15 tests)

Huit tests ciblés confirmés par i3b. Les 54 lignes dans build/057/paired/measures.json correspondent aux résultats du témoin build/057/baseline-final.jsonl. Trois séries alternées de trois paires, sans runner 026 au début et à la fin. Défaut 18 appels contre 18, correction 9 contre 18, rejeu 0 contre 18. Zéro divergence sur 27 comparaisons. Écarts cumulés +507,9858 ms, −232,4928 ms et −593,7064 ms. Tokens indisponibles. Mesures exploratoires sur compilation Python isolée. Aucun gain de durée garanti sur la CI.

Relecture r3b favorable sur le code local. --full contrôle les seules paires déclarées, sans promotion. Une interruption après transaction exige un rapprochement manuel. La confirmation C3 du build de confiance sur le candidat isolé manque. Conserver 003 ouverte jusqu’à cette preuve. Le connecteur IntelliJ vise la racine principale. Réglages .idea locaux hors périmètre et préservés.

Tâche ouverte, aucun renommage.
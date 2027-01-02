# 002 – Contrôler les exemples HTTP et relier les preuves aux exigences

- Dépend de : #001
- NFR: NFR-S-002 NFR-S-006 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-W-001 NFR-W-002 NFR-W-005 NFR-W-007 NFR-W-008

Reproduire la dérive d’un exemple HTTP entre bilan et reprise. Refuser avant création du plan tout ajout, suppression, renommage ou changement de contenu des exemples ouverts ou terminés depuis le bilan. Détecter aussi la dérive des exemples des tâches initiales pendant le premier cycle sous mandat. Accepter une clôture régulière à contenu identique et les nouvelles tâches issues de la validation. Conserver le mode manuel.

Tester les cas de refus et la reprise à contenu constant dans un dépôt jetable. Vérifier la reprise après interruption, l’absence d’un marqueur de contexte fictif dans les sorties et la correspondance des exigences avec les assertions et preuves. Actualiser le guide et contrôler le dossier avec `python -B tools/workflow.py --story 078`. La qualification de livraison reste propre à chaque révision.

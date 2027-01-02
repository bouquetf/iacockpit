# P1 - Réserver la reprise d’une attente vérifiée

- Dépend de : aucune
- NFR: NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-W-001

Lire AGENTS.md, CONTRIBUTING.md, story.md, conception.md et qualite.md.
Conserver Java 25 et écrire le code, les commentaires et les tests en anglais.
Implémenter tools/resume_story.py et tools/test_resume_story.py en Python 3.13
standard. Le coordinateur Codex planifié consomme les résultats JSON de
`check`, `claim` et `finish` avec une politique locale et un registre privé.
Vérifier à nouveau les preuves lors de la réservation, tracer l’issue, isoler
les attentes et ne jamais exécuter de texte issu du cockpit. Le coordinateur
gère la planification, l’appel aux agents et le guide séparément.

Exécuter `python -B -m unittest tools.test_resume_story tools.test_workflow`.
Exiger zéro échec. Couvrir les quatre critères, notamment un changement de
révision, une décision pendante, une reprise concurrente et une interruption.
Aucun accès réseau réel, secret ou changement de droits dans les tests.
Consigner la commande et les limites pour le guide.

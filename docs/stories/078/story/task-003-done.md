# 003 – Protéger les tâches déjà terminées au début du mandat

- Dépend de : #002
- NFR: NFR-S-002 NFR-S-006 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-W-001 NFR-W-002 NFR-W-005 NFR-W-007 NFR-W-008

Conserver dès le démarrage sous mandat l’identité et le contenu des tâches déjà terminées. Refuser toute poursuite automatique si l’une est rouverte, modifiée ou supprimée avant le bilan. Ne jamais présenter sa réouverture comme une création. Conserver la clôture ordinaire, les corrections sous un numéro neuf, la limite de deux tentatives et la compatibilité manuelle des anciens dossiers.

Reproduire les écarts de la tentative `4e4f6526`, contrôler l’absence de plan après refus et vérifier la reprise légitime. Tester aussi la stabilité de l’inventaire entre bilan et reprise. Exécuter `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` et vérifier la documentation.

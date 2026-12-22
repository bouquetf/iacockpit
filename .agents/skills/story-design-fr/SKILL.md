---
name: story-design-fr
description: Concevoir explicitement une story avant tasks-fr et revoir les changements d’architecture avant leur implémentation.
---

# Conception technique

1. Lire story, critères, décisions d’architecture, contraintes du dépôt, API et composants réels. Identifier le besoin de conception. Pour un correctif local réversible documenter le changement et le test en quelques lignes. Ne pas ignorer cette étape pour une petite story.
2. Confier à design_architecture les frontières et variantes, à design_contract les interfaces et données si touchées, à design_experience les parcours si visibles. Séparer ces lectures. Impliquer qa_securite pour les droits, données sensibles ou flux sortants. Relever les dépendances entre stories.
3. Décrire dans docs/stories/NNN/conception.md le contexte, flux nominal et erreurs, composants modifiés, contrats, états UI, stratégie de données et de retour arrière, options écartées, décision et impacts. Référencer les critères. Pour un choix structurant durable, joindre une décision datée avec alternatives et conséquences dans la documentation d’architecture du projet. Ne pas publier de décision non arbitrée comme acquise.
4. Appeler [story-nfr-fr](../story-nfr-fr/SKILL.md) en mode stratégie. Faire confronter la proposition par qa_architecture aux conventions et à la faisabilité des tests. Rendre les désaccords bloquants visibles avant découpage, demander l’arbitrage seulement s’il reste nécessaire. Conserver le document et son statut en reprise. Réouvrir la conception si le contrat ou les risques changent. Transmettre les décisions et les références aux tâches.

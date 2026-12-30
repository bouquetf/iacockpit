---
name: story-plan-fr
description: Planifier un lot de stories, vérifier les dépendances et organiser les exécutions parallèles avant toute création de branche.
---

# Planifier les stories

1. Lire docs/stories/plan-implementation.md, les stories demandées et leurs prérequis. Exécuter `python .agents/skills/story-plan-fr/scripts/plan.py` depuis la racine pour calculer les niveaux structurels. Les dossiers `NNN-done` restent consultables et satisfont les dépendances sans être programmés. Chaque niveau suppose les précédents terminés. Le graphe seul ne prouve aucune fusion. Tenir compte des [précisions sur les dépendances](../story-loop-fr/references/integration.json). Avant de démarrer ou de reprendre un lot, exécuter `python -B .agents/skills/story-loop-fr/scripts/cycle.py preflight NNN`. Si une preuve manque sur la référence distante, vérifier si la référence locale nécessite un rafraîchissement. Conserver l’attente de dépendance tant que la livraison n’est pas confirmée. Pour une clôture intégrée, le dossier archivé et le contrôle de livraison doivent correspondre à la même révision.
2. Confier à story_planning le contrôle des dépendances implicites, des branches intégrées, du contrat API, de la numérotation des migrations et des ressources partagées. Consulter [l’isolation](../story-loop-fr/references/parallelisme.md). Sérialiser les modifications incompatibles. Partager un SHA de base vérifié pour les stories indépendantes.
3. Rendre une table story, prérequis réellement intégrés, niveau, risques, responsable, racine, état disponible ou bloqué. Ne pas écrire de branche en mode plan. En cas de cycle ou d’ambiguïté bloquer les stories concernées et signaler les corrections à apporter au plan.

---
name: story-prepare-fr
description: Préparer une story dans un worktree indépendant, vérifier les prérequis et le découpage avant réalisation.
---

# Préparer une story

- Depuis la racine vérifier `python tools/workflow.py` puis appliquer [story-plan-fr](../story-plan-fr/SKILL.md). Vérifier que la base contient les skills et la story. Confier les diagnostics en lecture seule à story_workspace. Ne pas deviner une branche parente. Ne pas transférer des modifications locales.
- Pour une demande de préparation effective, réutiliser le worktree explicitement associé ou créer un espace distinct par story avec `git worktree add -b story/002-slug ../iacockpit-002 <sha>` en adaptant les paramètres vérifiés. Refuser collision, branche déjà utilisée ou destination occupée. Vérifier la racine et HEAD. Si le client ne peut pas ouvrir l’espace, transmettre son chemin sans exécuter dans la mauvaise copie.
- Exécuter [story-quality-fr](../story-quality-fr/SKILL.md) en mode cadrage, puis [story-design-fr](../story-design-fr/SKILL.md) avec sa stratégie non fonctionnelle. Si aucun découpage n’existe, appliquer [tasks-fr](../tasks-fr/SKILL.md) dans cet espace avec les critères et contrôles retenus. Traiter les prérequis d’outillage nécessaires avant les tâches dépendantes. Préserver les prompts existants. Vérifier le plan de cycle et les questions ouvertes. Après découpage, même existant, lancer `python -B tools/workflow.py --story 001` avec le numéro réel. Comparer les exigences des spécifications au périmètre, vérifier les exclusions et la couverture des anciens formats à la main.
- Fournir chemin, branche, base, ressources réservées et commande de boucle. Aucune installation globale ni publication implicite.

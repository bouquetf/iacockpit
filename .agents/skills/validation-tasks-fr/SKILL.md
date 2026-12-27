---
name: validation-tasks-fr
description: Convertit un audit local d’une story en tâches correctives au format tasks-fr, avec traçabilité, reprise sans doublon et vérification des dépendances. Utiliser après validation-workflow-fr ou pour reprendre un dossier existant.
---

# Transformer un audit en tâches

`$validation-tasks-fr story 001` utilise le dernier dossier daté contenant un index pour cette story. Accepter un chemin d’index explicite dans sa propre arborescence. Si la story ou l’index manque, signaler le fichier absent sans inventer de tâche. Ne jamais lancer d’audit ni de correction depuis cette skill.

Respecter la politique de l’audit. Sous `errors-v1`, réserver les corrections bloquantes aux erreurs nouvelles ou aggravées et aux obligations non satisfaites. Ne pas ouvrir de blocage pour une inspection recommandée absente. Avec `regressions-v1`, convertir uniquement les diagnostics `new` et `worsened` en corrections. Pour `pending`, limiter la fiche à la collecte ou revue manquante et maintenir la pause jusqu’à preuve valide. Conserver les autres contrôles et les règles strictes des anciens plans.

Pour une correction portant sur un critère NFR, reprendre son identifiant de story dans le contexte et préciser le test de régression. Pour un contrôle technique indépendant des critères produit, utiliser NONE avec justification. Avant conversion, relier chaque obligation au critère, à la politique ou à une décision explicite de l’utilisateur. Ne pas transformer une suggestion, une limite exploratoire ou un exemple de procédure en prérequis. En cas de divergence avec une fiche bloquante existante, signaler le conflit et consigner l’arbitrage dans le plan actif sans réécrire l’audit ni déclarer le constat résolu. Ne pas accumuler les scénarios historiques déjà couverts par la suite requise.

1. Lire [tasks-fr](../tasks-fr/SKILL.md), la story, le plan éventuel, la spécification, les tâches ouvertes et terminées, les fiches et le code actuel. Appliquer le gabarit de tasks-fr et les [règles de reprise](references/regles.md). Ne pas toucher aux questions et hypothèses étrangères à cette passe.
2. Depuis la racine lancer `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/<édition>/index.md` en adaptant le chemin. Le script lit seulement les fichiers et propose le prochain numéro. En cas de conflit, traiter le diagnostic avant toute création.
3. Déléguer la rédaction à `qa_planification` avec l’index, le périmètre et les règles, sans autre délégation. Si le profil est indisponible, transmettre son TOML à un agent générique ou appliquer localement ses instructions. Un seul rédacteur. Aucun changement de code, test, référence visuelle ou état Git.
4. Relancer le contrôle avec `--strict` après création. Vérifier également `python -B tools/workflow.py --story 001` pour la story réelle et comparer chaque attribution aux fiches. Un profil absent, inconnu ou ambigu interdit de déclarer la conversion terminée. Vérifier également l’exécutabilité des commandes, les signatures et le contenu des exemples. Si un blocage subsiste, le rendre explicite. Restituer la correspondance identifiants → tâches, les créations et réutilisations, l’ordre et la première tâche disponible. Ne déclarer aucune anomalie résolue durant cette étape.

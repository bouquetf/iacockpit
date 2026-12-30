---
name: story-orchestrator-fr
description: Piloter une ou plusieurs stories du plan à la restitution, dans des worktrees indépendants et avec contrôle des mandats.
---

# Orchestrer le développement

Définir un mandat par résultat avec [story-loop-fr](../story-loop-fr/SKILL.md). Regrouper les choix compatibles dans un seul topo. Demander une décision uniquement à la limite du mandat ou à un contrôle humain requis. Distinguer une dépendance, une attente externe et une décision.

Avant toute mission de sécurité et en cas de refus `cyber_policy`, appliquer la [procédure d’interruption](../../../docs/guides/workflow.md#interruption-pour-risque-cyber). Transmettre ces limites aux agents concernés.

Lire [la gouvernance](../../../docs/architecture/gouvernance-agents.md). Le parent garde le contrôle des opérations Git et des ressources. Charger les profils depuis .codex/agents. Sans sous-agents, séparer les passes, expliciter la limite et demander une revue humaine si une indépendance stricte est requise.

1. En mode plan exécuter seulement [story-plan-fr](../story-plan-fr/SKILL.md) et restituer les dépendances, conflits et prérequis. En exécution fixer les stories demandées, la base et la capacité effective. Ne jamais traiter les dépendances non demandées automatiquement.
2. Appliquer [story-prepare-fr](../story-prepare-fr/SKILL.md) dans chaque espace autorisé. La préparation couvre cadrage, conception, stratégie non fonctionnelle puis tâches. Utiliser des sessions sans historique commun et une seule écriture par worktree. Si l’isolation ou les moyens manquent, sérialiser.
3. Appliquer [story-loop-fr](../story-loop-fr/SKILL.md) par story. Ne pas contourner ses arrêts. Identifier chaque bilan séparément dans une restitution commune avec état, décisions, preuves et travaux restants. Publier chaque question éligible dès que le rapport correspondant est disponible. Après chaque cycle, rendre la main et attendre le choix explicite du périmètre suivant ou, sur GO confirmé, de la livraison. Aucun push, fusion ou déploiement implicite. Ne pas démarrer une story dépendante sur un simple GO sans base intégrée.
4. Sur demande ultérieure de préparation de PR, appeler [story-delivery-fr](../story-delivery-fr/SKILL.md). Après publication de la branche, attendre le résultat Jenkins du SHA distant puis demander un nouvel accord humain avant fusion. Après fusion confirmée dans `master`, vérifier systématiquement la clôture `NNN-done` de story-delivery-fr puis appliquer [story-cleanup-fr](../story-cleanup-fr/SKILL.md) après chaque intégration, y compris les correctifs et la clôture.

5. Pour chaque fusion confirmée, y compris les correctifs et clôtures, confier à `iaflow_deployer` la [vérification du déploiement](../iaflow-deploy/SKILL.md) selon le [guide local](../../../docs/guides/deploiement-local.md). Conserver le paquet et les preuves avant nettoyage. Distinguer dans le bilan la révision intégrée, celle en service et les décisions en attente.

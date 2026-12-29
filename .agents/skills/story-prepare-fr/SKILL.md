---
name: story-prepare-fr
description: Préparer une story dans un worktree indépendant, vérifier les prérequis et le découpage avant réalisation.
---

# Préparer une story

- Depuis la racine vérifier `python tools/workflow.py` puis appliquer [story-plan-fr](../story-plan-fr/SKILL.md). Vérifier que la base contient les skills et la story. Confier les diagnostics en lecture seule à story_workspace. Ne pas deviner une branche parente. Ne pas transférer des modifications locales.
- Pour une demande de préparation effective, réutiliser le worktree explicitement associé ou créer un espace distinct par story avec `git worktree add -b story/002-slug ../iacockpit-002 <sha>` en adaptant les paramètres vérifiés. Refuser collision, branche déjà utilisée ou destination occupée. Vérifier la racine et HEAD. Si le client ne peut pas ouvrir l’espace, transmettre son chemin sans exécuter dans la mauvaise copie.
- Exécuter [story-quality-fr](../story-quality-fr/SKILL.md) en mode cadrage, puis [story-design-fr](../story-design-fr/SKILL.md) avec sa stratégie non fonctionnelle. Si aucun découpage n’existe, appliquer [tasks-fr](../tasks-fr/SKILL.md) dans cet espace avec les critères et contrôles retenus. Traiter les prérequis d’outillage nécessaires avant les tâches dépendantes. Préserver les prompts existants. Vérifier le plan de cycle et les questions ouvertes. Après découpage, même existant, lancer `python -B tools/workflow.py --story 001` avec le numéro réel. Comparer les exigences des spécifications au périmètre, vérifier les exclusions et la couverture des anciens formats à la main.
- Fournir chemin, branche, base, ressources réservées et commande de boucle. Aucune installation globale ni publication implicite.

## Contrôle à la création et à chaque reprise

Dès la vérification de la racine et de HEAD, avant les tâches dépendantes, lancer `python -B tools/workspace_check.py` dans le worktree de confiance. Le checkout applique les réglages versionnés de ce worktree. Examiner tout écart du profil, du SDK ou de Gradle sans restauration forcée. Ne jamais copier le dossier IDE, les préférences, les sources de données, les secrets ou les caches d'un autre espace.

Pour un JDK 25 installé par IntelliJ ou Scoop, consulter le [guide SDK](../../../docs/guides/workflow.md#sélectionner-le-jdk-25-dans-intellij-ou-scoop). Remplacer `--ide-sdk` par `--ide-jdk-table <table-locale>` pour contrôler l’entrée `temurin-25` sans exécuter les chemins du XML. Garder `--ide-gradle` si la sélection de la JVM Gradle est implicite. Ne jamais copier la table personnelle.

Dans IntelliJ, sélectionner **Project Default**, relever les chemins réels de **Project SDK** et **Gradle JVM** et vérifier chaque plugin actif dans **Settings > Plugins**. Relancer avec `--ide-sdk "<jdk>" --ide-gradle "<jdk-gradle>"`, une option `--active-plugin "<nom>"` par plugin effectivement actif et `--probe-gradle` après vérification du wrapper et de la disponibilité locale de sa distribution (le wrapper peut télécharger la distribution avant le mode hors ligne). En cas de dépendances manquantes, suivre la procédure locale `npm ci` dans `web` après contrôle du verrou, hors audit. Le code 1 suspend les tâches dépendantes jusqu'à correction et nouveau passage à 0. Le code 2 signale des arguments invalides. Rapporter les statuts sans chemins personnels.

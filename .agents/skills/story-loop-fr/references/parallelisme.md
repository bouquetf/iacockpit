# Isolation des stories

Avant la boucle, privilégier une branche et un worktree par story indépendante. Préparer les espaces séparément sur demande. La boucle ne crée ni branche ni worktree.

1. Vérifier les dépendances entre stories, la base intégrée et les fichiers à risque (migrations, OpenAPI, client généré, changelog). Sérialiser les modifications incompatibles. Attendre la fusion des prérequis ou expliciter la branche parente.
2. Vérifier que la base contient les skills, agents, règles et spécifications requis. Les fichiers locaux non suivis restent dans le worktree initial. Ne pas les copier implicitement. Depuis la base choisie, exemple de préparation externe avec `git worktree add -b story/002-exemple ../iacockpit-002 <sha-base>`. Vérifier branche et chemin avec `git worktree list`. Si nécessaire, préparer le découpage avec tasks-fr dans cet espace.
3. Une session par racine, avec son projet IDE, ses dépendances, sa base de données, ses ports, ses volumes, son projet Compose et ses sessions Playwright distincts. Vérifier les noms et ports fixes même avec un nom de projet Compose unique. Ne jamais arrêter les services d’un autre espace.
4. Lancer story-loop-fr dans chaque espace. Transmettre la base de comparaison au validateur pour inclure les commits de la story. Garder les bilans et la documentation par story. Réconcilier les entrées de CHANGELOG.md à l’intégration.
5. Après restitution, préparer séparément la PR sur demande. Revalider le résultat combiné avec la branche cible à jour avant fusion. Conserver les espaces jusqu’à vérification et demande de nettoyage.

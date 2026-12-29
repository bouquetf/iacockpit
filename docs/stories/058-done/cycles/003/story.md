# Story #058 : Préparer les worktrees et inspecter avec Qodana avant commit

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que contributeur, je veux retrouver le profil IDE du projet dans chaque worktree et détecter les régressions avant le commit.

## Critères d'acceptation

- [ ] À la création ou reprise, appliquer de façon idempotente les réglages versionnés du dépôt, vérifier JDK 25, JVM Gradle, dépendances web, profil Project Default et plugins requis. Préserver les modifications locales. Exclure secrets, sources de données privées, caches et préférences personnelles.
- [ ] Comparer sur des cas témoins les règles IntelliJ et Qodana par langage, y compris les avertissements faibles. Documenter versions, licence, fonctionnement local et coût à froid et à chaud. Conserver une inspection complémentaire pour chaque écart obligatoire. Aucune publication externe automatique.
- [ ] Avant commit, lancer Qodana sur un instantané de l’index Git avec le contexte nécessaire. Comparer à HEAD pour le commit et conserver la comparaison avec la cible pour la story. Ignorer les modifications non indexées sans toucher au poste. Vérifier que l’index correspond encore au résultat.
- [ ] Réutiliser une analyse identique valide. En cas de coût excessif mesuré, anticiper l’analyse pendant le travail et vérifier son empreinte avant commit. Un contrôle requis manquant suspend la validation. Le contrôle CI reste indépendant du hook.

## Tests automatisés

- Créer deux worktrees, relancer la préparation avec un SDK absent et vérifier l’isolation puis la reprise sans écrasement.
- Indexer partiellement un fichier, corriger seulement la copie de travail et vérifier que la régression indexée bloque encore. Tester aussi un changement d’index pendant l’analyse et une règle IDE non couverte.

## Documentation

Documenter installation, mesure du délai, couverture comparée et solution de repli dans le guide du workflow. Voir le [plan d’implémentation](../../../plan-implementation.md) et la [spécification CI/CD](../../../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je détecte le défaut du contenu que je vais réellement enregistrer.

## Dépendances

- [Story #056](../../../056-done/story.md)

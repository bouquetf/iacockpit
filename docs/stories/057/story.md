# Story #057 : Réutiliser les contrôles et mesurer le coût de validation

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur, je veux recevoir les résultats utiles après chaque correction pour éviter les relances et lectures répétées.

## Critères d'acceptation

- [ ] Avant optimisation, mesurer par phase durée, appels aux outils et tokens disponibles. Indiquer les mesures indisponibles. Rejouer le même scénario après activation et publier les écarts avec le nombre de contrôles réutilisés.
- [ ] Indexer les preuves par contrôle, contenu réel des entrées et dépendances, référence, commande, versions, profil et environnement. Invalider les résultats affectés ou incertains. Ne jamais réutiliser une preuve partielle comme succès.
- [ ] Après correction, ne rejouer que les contrôles affectés. Vérifier une fois la couverture complète du candidat final dans son build de confiance. Aucun résultat local ne permet seul une promotion.
- [ ] Fournir aux agents une synthèse JSON expurgée avec verdict, compteurs, régressions localisées et liens vers les rapports. Solliciter les spécialistes selon les risques et les obligations. Une attente externe inchangée ne déclenche ni nouvel agent ni nouveau cycle.

## Tests automatisés

- Modifier une dépendance puis un profil à SHA constant et vérifier les invalidations. Rejouer sans changement et compter les appels évités.
- Simuler deux tentatives sans preuve externe puis son arrivée. Vérifier une seule reprise et comparer le verdict à une exécution complète.

## Documentation

Publier le schéma de synthèse, la recette de mesure et les conditions de réutilisation. Voir le [plan d’implémentation](../plan-implementation.md) et la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux vérifier le gain de temps et retrouver le rapport complet en cas de doute.

## Dépendances

- [Story #056](../056-done/story.md)

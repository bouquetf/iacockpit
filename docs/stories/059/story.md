# Story #059 : Suivre la qualité de la branche principale avec SonarQube

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que responsable du projet, je veux suivre la qualité après chaque intégration pour distinguer l’évolution de la dette des régressions récentes.

## Critères d'acceptation

- [ ] Depuis Jenkins, analyser chaque SHA intégré à la branche principale sur une instance SonarQube locale persistante. Associer analyse, build et SHA. Isoler les essais de branches et éviter les doublons lors des reprises.
- [ ] Conserver les tendances de dette, problèmes, duplication et couverture globale et sur le nouveau code. Importer les rapports de couverture Java et web disponibles. Distinguer une mesure absente d’un zéro. Documenter la référence du nouveau code, les changements de profil, la rétention et la restauration.
- [ ] Publier un bilan synthétique avec lien local et alerte en cas de dégradation. Ce suivi après intégration est informatif. Il ne remplace aucune preuve obligatoire du candidat et ne déclenche aucune correction automatique de dette historique.
- [ ] En cas de panne, signaler la lacune et reprendre dans l’ordre sans bloquer les commits. Vérifier licence, ressources et confidentialité. Réserver les identifiants au pipeline de confiance.

## Tests automatisés

- Intégrer deux révisions avec couverture et duplication différentes. Vérifier les tendances et l’absence d’un build de branche dans la série.
- Interrompre le service, reprendre deux fois et restaurer les données. Vérifier la chronologie, l’unicité des analyses et l’absence de secrets dans les traces.

## Documentation

Compléter le guide Jenkins avec lecture des tendances, reprise, sauvegarde et limites de l’édition retenue. Voir le [plan d’implémentation](../plan-implementation.md) et la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux suivre les effets des décisions techniques sur plusieurs versions.

## Dépendances

- [Story #027](../027-done/story.md)

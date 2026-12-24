# Story #061 : Migrer les scripts Python de CI/CD vers des plugins Jenkins

**Lot :** Infrastructure projet CI/CD locale

## Description

Remplacer progressivement les responsabilités des scripts Python de ci/ par des plugins Jenkins maintenus ou développés pour le projet.

## Critères d'acceptation

- [ ] Inventorier chaque script et son contrat. Comparer couverture, licence, maintenance, compatibilité Jenkins, permissions et coût. Justifier chaque extension spécifique et chaque exception temporaire avec une échéance.
- [ ] Migrer un premier parcours de bout en bout puis chaque responsabilité retenue. Épingler les versions et automatiser leur installation sur un contrôleur vierge. Retirer les scripts remplacés après preuve de parité.
- [ ] Préserver le pipeline de confiance, les agents isolés sans socket Docker, la protection des secrets et le lien entre SHA, tentative, paquet et preuves. Conserver les commandes locales indépendantes de Jenkins.
- [ ] Garantir la reprise sans double déclenchement et le retour à la version précédente avec historique lisible. Coordonner les changements avec #027 à #029 et #059 sans bloquer leur livraison.

## Tests automatisés

- Comparer les résultats avant et après migration sur succès, échec, rejeu, redémarrage, plugin incompatible et retour arrière. Vérifier les droits sur un Jenkins jetable.

## Documentation

Publier la matrice de remplacement, les versions compatibles et la procédure de restauration.

## Valeur utilisateur

Maintenir la CI depuis Jenkins et limiter les dépendances Python et les scripts à exploiter.

## Dépendances

- [Story #026](../026-done/story.md)

# Story #056 : Distinguer les régressions de la dette existante

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que relecteur, je veux identifier les défauts imputables au changement pour limiter les corrections à la story.

## Critères d'acceptation

- [ ] Comparer les diagnostics statiques de la référence et du candidat à outils, profils et périmètres comparables. En local, enregistrer l’ancêtre commun avec la cible. Pour le candidat combiné, utiliser le parent cible. Identifier les deux contenus par empreinte.
- [ ] Bloquer toute erreur ou tout avertissement nouveau ou aggravé, y compris faible. Classer séparément les constats inchangés et résolus. Rapprocher par règle, emplacement logique et contexte avec suivi des renommages. Un simple déplacement de ligne ne crée pas de régression.
- [ ] En cas de référence absente, incompatible ou ambiguë, recalculer ou demander une revue ciblée. Suspendre la décision sans boucle si la preuve reste indisponible. Maintenir les exigences de compilation, tests, sécurité, architecture et couverture des contrôles.
- [ ] Aligner les règles de validation, les missions des agents, les fiches de correction et la décision de livraison à partir du prochain cycle ouvert après activation. Conserver les verdicts passés.

## Tests automatisés

- Comparer un fichier renommé avec un avertissement ancien, un second exemplaire ajouté et une sévérité accrue. Seuls les deux derniers cas exigent correction.
- Rejouer une validation avec profil modifié puis référence indisponible. Vérifier la mise en attente et la reprise sur preuve valide.

## Documentation

Décrire la référence, les critères de rapprochement et la migration dans le guide du workflow. Voir le [plan d’implémentation](../plan-implementation.md) et la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux livrer une correction sans reprendre les défauts historiques du fichier.

## Dépendances

- [Story #001](../001-done/story.md)

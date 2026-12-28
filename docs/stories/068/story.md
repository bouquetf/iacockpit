# Story #068 : Construire un dépôt avec son propre profil de CI

**Lot** — [CI locale multi-projets](../../specification/ci-cd-locale.md#ci-locale-multi-projets)

## Description

En tant que mainteneur principal, je veux choisir les outils, commandes et rapports de chaque dépôt afin de tester un projet sans dépendance à IA Cockpit.

## Critères d'acceptation

- [ ] Associer au catalogue un profil versionné de confiance décrivant l’environnement jetable, les étapes obligatoires, leurs rapports et les éventuels livrables. Ajouter un profil par configuration sans modifier le pipeline commun. Refuser un profil inconnu ou incomplet sans exécuter de profil par défaut.
- [ ] Conserver les contrôles, le candidat combiné et les règles de promotion d’IA Cockpit. Construire et tester un exemple Python autonome sans Gradle, Node, base de données ni application Cockpit. Aucun déploiement, publication ou fusion pour ce second projet.
- [ ] Exécuter une copie propre sans secrets Jenkins, socket Docker hôte ni accès aux données du poste. Le code candidat ne peut remplacer le pipeline ou alléger les contrôles. Distinguer une tentative de métadonnées d’un build réussi.
- [ ] Relier le verdict et les rapports au dépôt, à la référence, aux SHA et parents applicables, à la tentative, au build, au pipeline, au profil et aux empreintes des livrables éventuels. Une preuve requise absente, périmée ou issue d’un autre projet bloque le succès et toute promotion.
- [ ] Vérifier les [exigences transversales](../plan-implementation.md#couverture-de-la-ci-multi-projets) sur le périmètre modifié et joindre les résultats au bilan.

- NFR: NFR-S-002 NFR-S-006 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-Q-007

## Tests automatisés

- Sur les deux profils, comparer les étapes et résultats attendus sur succès puis test rouge. Vérifier la parité avec #027 et la présence du diagnostic expurgé après échec. Chercher un secret fictif dans les sorties des deux parcours.
- Modifier le Jenkinsfile candidat, omettre un rapport puis substituer celui de l’autre dépôt au même SHA. Vérifier les refus et l’absence de promotion. Changer le profil à SHA constant et vérifier que l’ancienne preuve ne suffit plus.

## Documentation

Documenter le format du profil, ses dépendances initiales, un exemple minimal reproductible et la lecture du verdict.

## Valeur utilisateur

Intégrer une autre technologie sans reproduire la chaîne de construction du cockpit.

## Dépendances

- [Story #067](../067/story.md)

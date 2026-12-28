# Story #069 : Relancer et nettoyer les builds sans affecter les autres projets

**Lot** — [CI locale multi-projets](../../specification/ci-cd-locale.md#ci-locale-multi-projets)

## Description

En tant que mainteneur principal, je veux diagnostiquer et reprendre un build par projet afin de partager les agents sans perdre les résultats des autres dépôts.

## Critères d'acceptation

- [ ] Distinguer dans Jenkins les tentatives par dépôt, branche et SHA. Relancer explicitement une tentative avec son parent dans le bon projet. Refuser une référence suspendue. Réconcilier file et historique après interruption avant tout nouvel envoi.
- [ ] Limiter Jenkins à deux exécutions actives au total et une par couple dépôt et branche. Deux branches main de dépôts distincts peuvent avancer ensemble. Une demande supplémentaire attend une place.
- [ ] Isoler réseaux, espaces de travail, volumes, caches inscriptibles, rapports et artefacts par projet et tentative. Ne donner au code testé aucun accès aux ressources d’un autre projet. Conserver les protections des instances de test IA Cockpit.
- [ ] Après arrêt des admissions et résolution des tentatives en cours, retirer un dépôt sans effacer le clone ni les autres jobs. Nettoyer uniquement les ressources temporaires attribuées à la tentative. Préserver les synthèses expurgées 14 jours par défaut et l’expiration des instances de test inactives après 24 h selon #029.
- [ ] Vérifier les [exigences transversales](../plan-implementation.md#couverture-de-la-ci-multi-projets) sur le périmètre modifié et joindre les résultats au bilan.

- NFR: NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-008 NFR-C-010 NFR-C-011 NFR-Q-001 NFR-Q-006 NFR-Q-009

## Tests automatisés

- Soumettre trois demandes sur deux projets, dont deux sur la même branche du premier avec des SHA différents. Mesurer les intervalles et le pic global. Contrôler les accès croisés avec des marqueurs synthétiques et des artefacts homonymes.
- Interrompre un agent et redémarrer Jenkins. Vérifier la reprise sans doublon et la filiation d’une relance. Répéter le nettoyage après interruption, comparer les inventaires et relire hors ligne le rapport d’échec. Vérifier que le second build et l’instance de test témoin restent intacts.

## Documentation

Décrire la recherche d’un build, la reprise, le retrait d’un projet et les vérifications avant et après nettoyage.

## Valeur utilisateur

Exploiter une seule CI au quotidien même lorsqu’un projet échoue.

## Dépendances

- [Story #029](../029/story.md)
- [Story #068](../068/story.md)

# 082 - Fournir Git aux tests Java dans le runner Jenkins

En tant que développeur, je veux que les tests créant un dépôt temporaire
puissent utiliser Git dans l’image de test, pour qu’une même révision soit
vérifiable sur une branche et sur master, indépendamment du poste.

## Origine

La [PR n° 101](https://github.com/bouquetf/iacockpit/pull/101) a livré le
journal des consignes. Sur [4406f0e](https://github.com/bouquetf/iacockpit/commit/4406f0edffcdc851df7b02df3bf63981b093ad1e),
les builds Jenkins permanents [20](http://127.0.0.1:18080/job/iacockpit-master/20/)
et [21](http://127.0.0.1:18080/job/iacockpit-master/21/) se sont arrêtés sur
`:test`. La reproduction isolée a identifié trois échecs sur 244 lors de la
création de `InstructionRepository`. L’image permanente ne contient pas Git.
Les 28 suites passent avec l’image de la PR. Le diagnostic reste distinct de
la qualification de l’image qui sera produite par cette story.

## Dépendances

- [#026](../026-done/story.md) fournit le runner de validation.
- [#036](../036-done/story.md) fournit les scénarios réels. Elle reste archivée.

## Critères d’acceptation

- CA1. L’image finale de test contient une version explicite de Git et ses
  dépendances vérifiées. Une origine non authentifiée ou une empreinte
  différente fait échouer la construction avant utilisation du paquet.
- CA2. Sous l’utilisateur non privilégié du runner, sans accès externe ni
  montage du poste, la sonde crée un dépôt nu, écrit un objet et le relit.
  Le contrôle échoue clairement si Git manque ou ne peut pas être exécuté.
- CA3. Sur un même SHA avec JDK 25 et PostgreSQL 17 isolé, les deux cas
  d’InstructionJourneyTest et le cas de ProfileTest utilisant
  InstructionRepository passent avec la suite complète, sans exclusion.
  Une erreur reste un échec, avec un rapport expurgé consultable.
- CA4. La procédure identifie l’image par son empreinte immuable, vérifie
  celle réellement employée dans le manifeste et décrit le retour à l’image
  précédente. Le résultat d’un ancien build et son paquet restent inchangés.

- NFR: NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-W-001 NFR-W-002 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008

## Tests automatisés

La [tâche 001](story/task-001-done.md) couvre les refus et le parcours nominal.
Les résultats du diagnostic constituent le point de comparaison. Le nombre
de tests est un relevé historique, sans seuil figé pour une future révision.

## Périmètre

Suivre la [spécification CI](../../specification/ci-cd-locale.md) et les
[exigences transversales](../../specification/exigences-non-fonctionnelles.md).
Aucune modification de l’application, du journal, des règles de promotion ou du
parcours agent de [#037](../037/story.md). L’activation sur Jenkins partagé,
la publication et le déploiement nécessitent leurs propres décisions.

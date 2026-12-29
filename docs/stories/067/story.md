# Story #067 : Enregistrer plusieurs dépôts sur le même Jenkins

**Lot** — [CI locale multi-projets](../../specification/ci-cd-locale.md#ci-locale-multi-projets)

## Description

En tant que mainteneur principal, je veux déclarer mes dépôts locaux une seule fois afin de suivre leurs branches dans une seule file Jenkins.

## Critères d'acceptation

- [ ] Attribuer à chaque dépôt un alias stable, un clone local privé, des références admises, une cible éventuelle et un profil de confiance. Afficher les jobs prévus avant application. Refuser les doublons, collisions et chemins invalides sans modifier la configuration active.
- [ ] Conserver les jobs, historiques et tentatives existants d’IA Cockpit. Distinguer deux branches main par alias de dépôt et référence. Conserver les deux pipelines d'IA Cockpit sans recréer un job par branche. Réappliquer la configuration et redémarrer sans dupliquer les jobs ni désactiver ceux hors gestion. Signaler une modification concurrente.
- [ ] Garder un opérateur local et le compte technique de l’adaptateur. Refuser les déclenchements anonymes ou hors catalogue côté serveur. Journaliser opération, alias et résultat sans secret.
- [ ] Observer deux clones en lecture seule. Dédupliquer par dépôt, référence, SHA et cible éventuelle. Suspendre un dépôt sans perdre son historique ni interrompre l’autre. Avant #068, limiter un nouveau dépôt sans profil exécutable à la vérification des métadonnées, sans verdict de build.
- [ ] Vérifier les [exigences transversales](../plan-implementation.md#couverture-de-la-ci-multi-projets) sur le périmètre modifié et joindre les résultats au bilan.

- NFR: NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009

## Tests automatisés

- Sur Jenkins jetable, migrer la configuration actuelle puis ajouter deux clones synthétiques au même SHA. Vérifier deux admissions, une par alias, même après perte de réponse et redémarrage. Comparer les historiques et un job témoin hors catalogue.
- Soumettre une référence interdite, un alias ambigu et deux modifications concurrentes. Vérifier le refus sans effet, la trace expurgée et la reprise après correction. Rendre un clone indisponible et vérifier que l’autre progresse.

## Documentation

Fournir un exemple à deux dépôts sans chemins privés, les étapes de migration, de suspension et de retour à la configuration précédente.

## Valeur utilisateur

Ajouter un projet sans installer un deuxième serveur Jenkins.

## Dépendances

- [Story #027](../027-done/story.md)
- [Story #070](../070-done/story.md) pour le routage des branches dans les deux pipelines.

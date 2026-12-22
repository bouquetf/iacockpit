# Story #048 : Appliquer des commandes composées à des objets liés

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux corriger ou regrouper plusieurs éléments afin de conserver leur provenance.

## Critères d'acceptation

- [ ] Prévisualiser cibles, effets et liens. Vérifier droits et révisions avant une transaction par décision. Un conflit sur une cible laisse visibles les autres décisions confirmées.
- [ ] Configurer un report qui clôt la source, retrouve ou crée une seule cible et relie les occurrences. Une correction vise uniquement l’élément choisi.
- [ ] Un regroupement ajoute seulement les éléments absents et clôt la source avec motif et lien. Une cible ambiguë exige clarification. Journaliser avant, après et résultat. Vérifier une issue incertaine avant rejeu.
- [ ] La date locale, le fuseau `Europe/Paris` et la précision d’origine sont conservés ; un créneau souple comme « soir » ne devient pas une heure inventée.
- [ ] Les contraintes « après » et « en dernier » sont conservées séparément de l’heure ; l’attribution d’un nouveau dernier rang le libère pour l’élément précédent sans déplacer les autres créneaux.
- [ ] « Aujourd’hui » et « demain » sont résolus au moment de la demande, pas à partir de la date de vue ; une contradiction entre date et jour provoque une demande de clarification avant écriture.

## Tests automatisés

- Test unitaire : calcul de fusion et déduplication.
- Test d’intégration : conflit multi-objet, annulation transactionnelle et rejeu.
- Test E2E : reporter deux objets, en corriger un puis regrouper sans doublon.

## Documentation

- Documenter commandes, conflits et regroupement UC-04 et UC-05 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Chaque décision reste explicable et réversible par correction.

## Dépendances

- [Story #046](../046/story.md) — Explorer des listes et reprendre une revue.
- [Story #047](../047/story.md) — Configurer les états et les suites d’une décision.

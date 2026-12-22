# Story #007 : Parcourir et rechercher le wiki de connaissances

**Lot :** 4

## Description

En tant qu’utilisateur, je veux parcourir et rechercher des fiches Markdown générées depuis les connaissances autorisées afin de naviguer d’un projet à une décision et à sa preuve.

## Critères d'acceptation

- [ ] Le wiki publie une arborescence lisible en UTF-8 avec pages d’accueil, projets et connaissances ; les pages indiquent un identifiant et une révision.
- [ ] Les liens Markdown utilisent des identifiants stables et restent valides après renommage ; les liens entrants permettent de retrouver les pages qui citent une connaissance.
- [ ] Je peux retrouver une page par titre et par contenu, filtrer selon les dimensions disponibles et ouvrir l’extrait correspondant.
- [ ] Une correction métier validée déclenche une projection cohérente ; pages, index de recherche et liens affichés correspondent à une même génération identifiée.
- [ ] Une révocation ou suppression de preuve invalide immédiatement titres, textes et liens dérivés pour le lecteur concerné, même si le générateur est arrêté.
- [ ] Le wiki reste consultable sans inférence ; une panne du générateur laisse la fiche métier courante accessible et permet une reconstruction.
- [ ] Publier ensemble fiches UTF-8, liens entrants, alias et index. Limiter les exports datés aux collections autorisées.

## Tests automatisés

- Test unitaire : génération déterministe des pages et liens stables.
- Test d’intégration : recherche dans la génération publiée et révocation avant régénération.
- Test E2E : naviguer accueil → projet → décision, la retrouver par titre et contenu, la renommer et vérifier les liens.
- Test de régression : renommer puis révoquer une preuve pendant l’arrêt du générateur et vérifier aussi les suggestions.

## Documentation

- Documenter le format des pages, la génération, l’export autorisé et les règles de publication des droits.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), WIKI-01, WIKI-02 et architecture du wiki Markdown.

## Valeur utilisateur

Les connaissances validées deviennent une documentation navigable, cohérente et utilisable même lorsque le modèle est indisponible.

## Dépendances

- [Story #006](../006/story.md) — Consigner des connaissances avec leur provenance.

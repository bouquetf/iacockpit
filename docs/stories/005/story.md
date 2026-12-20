# Story #005 : Regrouper des actions sans perdre leur provenance

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux regrouper une action dans une échéance existante afin d’éviter les doublons tout en conservant la trace de l’entrée initiale.

## Critères d'acceptation

- [ ] Je peux sélectionner une action source et une échéance cible identifiables avant de confirmer le regroupement.
- [ ] Le système ajoute uniquement les éléments manquants à la cible, clôt l’entrée d’origine avec le motif « regroupée » et conserve un lien stable vers la cible.
- [ ] Le regroupement est distinct d’un report : il ne crée pas une nouvelle action ni une occurrence cible en double.
- [ ] Une demande ambiguë ou une cible dont la révision a changé n’est pas appliquée silencieusement ; l’interface demande une sélection ou signale le conflit.
- [ ] La passerelle vérifie droits et révisions et journalise source, cible, valeurs modifiées et résultat confirmé ; un rejeu identique ne répète pas l’opération.

## Tests automatisés

- Test unitaire : calcul des éléments manquants et maintien des liens source-cible.
- Test d’intégration : regroupement atomique, refus en cas de révision périmée et idempotence.
- Test E2E : regrouper une action dans une échéance existante puis retrouver la provenance depuis les deux éléments.

## Documentation

- Documenter la différence entre report et regroupement et les motifs de clôture.
- Référence : [spécification du cockpit](../../specification/specification.md), « Report, ordre et temps » ; [architecture de référence](../../reference/specification-cockpit-local.md), UC-05.

## Valeur utilisateur

L’utilisateur peut consolider son planning sans effacer le chemin qui explique pourquoi une échéance existe.

## Dépendances

- Story #001 — actions et projets.
- Story #004 — occurrences et motifs de clôture.
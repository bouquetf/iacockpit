# Story #037 : Suivre une session interactive isolée

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux lancer un agent dans mon projet afin de recevoir un résultat attribué.

## Critères d'acceptation

- [ ] Une affectation explicite ouvre une tentative avec profil, harnais interchangeable, modèle et entrées versionnées. La préparation seule ne lance rien.
- [ ] Le harnais reçoit les seuls outils et données autorisés via la passerelle. Enregistrer étape, tentative, références et fin réelle.
- [ ] Au lancement d’une session locale, raccorder le harnais au service de consignes de #036. Pour la tentative en cours, transmettre uniquement la procédure choisie et les références demandées et autorisées au commit approuvé. Le journal permet de retrouver les versions effectivement transmises.
- [ ] À la reprise, utiliser le commit initial même si le dépôt a changé. Si la révision est indisponible ou les droits révoqués, signaler le blocage sans transmettre de contenu interdit ni basculer sur la dernière version.
- [ ] Un résultat incompatible avec le schéma de sortie ou une interruption est visible et ne fait pas progresser le workflow.

## Tests automatisés

- Test unitaire : validation de sortie et transitions.
- Test d’intégration : harnais simulé avec outil interdit puis résultat invalide.
- Test E2E : lancer une session locale et retrouver sa contribution après reconnexion.
- Test E2E SKL-01 : proposer deux procédures distinctes et lancer une session par le parcours utilisateur. Observer le contexte reçu à l’entrée du harnais, vérifier l’absence de la procédure non choisie et des fichiers non demandés. Modifier le dépôt, interrompre puis reprendre la tentative. Comparer les consignes reçues et le journal au commit initial.
- Test d’intégration : avec deux projets aux droits distincts, vérifier le refus d’une référence étrangère et d’un accès direct hors passerelle. Rendre Git indisponible puis le rétablir et vérifier la reprise de la même tentative.

## Documentation

- Documenter contrat du harnais, états et erreurs dans le guide de la story.
- Expliquer comment retrouver les consignes d’une tentative et reprendre après une indisponibilité. Voir [SKL-01](../../reference/specification-cockpit-local.md#L483) et les exigences [S3](../../specification/exigences-non-fonctionnelles.md#nfr-s-003), [S7](../../specification/exigences-non-fonctionnelles.md#nfr-s-007) et [R4](../../specification/exigences-non-fonctionnelles.md#nfr-r-004).
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je sais quel agent a réellement produit un résultat exploitable.

## Dépendances

- [Story #034](../034-done/story.md) — Dialoguer avec un modèle local sans sortie implicite.
- [Story #036](../036-done/story.md) — Retrouver les consignes réellement utilisées.

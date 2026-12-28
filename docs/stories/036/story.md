# Story #036 : Retrouver les consignes réellement utilisées

**Lot :** 1 — MVP

## Description

En tant que relecteur, je veux connaître les procédures chargées par chaque agent afin de reproduire son travail.

## Critères d'acceptation

- [ ] Résoudre par identifiant les skills Markdown, règles et prompts au commit retenu pour l’étape.
- [ ] Charger seulement la procédure et les fichiers explicitement requis et autorisés. Refuser références hors paquet ou interdites.
- [ ] Conserver la liste des références lues et leurs versions à la reprise malgré un changement du dépôt.

## Tests automatisés

- Test unitaire : résolution et confinement des chemins.
- Test d’intégration : changer le dépôt pendant la lecture et comparer les références.
- Test E2E : reprendre une étape et retrouver la procédure d’origine dans son journal.

## Documentation

- Documenter structure des paquets et preuve SKL-01 dans le guide de la story.
- Voir la [spécification](../../specification/specification.md) et la [référence](../../reference/specification-cockpit-local.md).

## Valeur utilisateur

Je peux expliquer une décision avec les consignes de son exécution.

## Dépendances

- [Story #035](../035-done/story.md) — Choisir des profils de projet et d’agents versionnés.

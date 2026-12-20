# Story #013 : Simuler les impacts d’un changement de planning

**Lot :** 5

## Description

En tant qu’utilisateur, je veux simuler le report d’une action et ses impacts avant de l’appliquer afin de décider en connaissance de cause.

## Critères d'acceptation

- [ ] La simulation déplace les échéances dans un scénario isolé et calcule les impacts connus sur créneaux, dépendances et jalons.
- [ ] Les durées inconnues restent explicitement inconnues ; le système ne les remplace pas par une estimation présentée comme certaine.
- [ ] Les vues de référence ne changent pas tant que l’utilisateur n’accepte pas le scénario ; l’abandon ne laisse aucune modification métier.
- [ ] À l’acceptation, la passerelle vérifie les droits et les révisions attendues, applique les changements de façon cohérente et journalise le scénario validé.
- [ ] Si une donnée a changé depuis la simulation, l’acceptation est refusée ou recalculée après présentation du nouvel impact ; elle n’écrase pas silencieusement le plan courant.
- [ ] Les vues jour et semaine convergent vers le plan confirmé après application.

## Tests automatisés

- Test unitaire : calcul des dépendances et propagation d’un déplacement avec durée inconnue.
- Test d’intégration : isolation du scénario, acceptation conditionnelle et conflit de révision.
- Test E2E : déplacer une préparation, voir un jalon affecté, abandonner puis répéter et appliquer le scénario.

## Documentation

- Décrire la distinction scénario/plan confirmé et les données utilisées pour calculer les impacts.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 5, UC-04 et VIE-01.

## Valeur utilisateur

L’utilisateur peut évaluer les conséquences d’un report sans risquer de modifier son planning avant décision.

## Dépendances

- Stories #001 et #004 — actions, occurrences et reports.
- Story #006 — restitution du contexte de simulation lors de la reprise.
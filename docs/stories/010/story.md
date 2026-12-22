# Story #010 : Suivre un workflow logiciel versionné

**Lot :** 7

## Description

En tant qu’utilisateur, je veux faire progresser un projet logiciel par étapes et profils d’agents identifiés afin de retrouver les décisions, questions et livrables qui conditionnent chaque relais.

## Critères d'acceptation

- [ ] Un profil versionné définit les étapes, livrables, rôles, préconditions, règles de passage et outils autorisés ; son identifiant et sa révision sont conservés avec chaque exécution.
- [ ] Le workflow peut représenter cadrage, spécification, réalisation, tests, revue et intégration, avec branches dépendantes et points de décision humains.
- [ ] Le dossier de transfert d’une étape contient l’objectif, les entrées et leur révision, livrables, décisions, questions ouvertes et contrôles déjà effectués.
- [ ] Le cockpit distingue une demande, une tentative, une annulation demandée, la fin effective d’un processus et la validation d’une étape.
- [ ] Une revue obligatoire porte sur le commit/révision soumis ; un constat bloquant empêche le passage, tandis qu’une recommandation consultative est visible et ne bloque pas seule.
- [ ] La découverte ou la proposition d’un profil n’exécute rien avant affectation explicite ; chaque agent reste limité aux données et opérations autorisées par le projet.
- [ ] Réutiliser le graphe et le registre. chercher_agent filtre par politique, entrées et capacités avant classement. Respecter le profil imposé. Dédupliquer les revues par étape, règle et révision.

## Tests automatisés

- Test unitaire : validation des transitions et règles obligatoires/consultatives.
- Test d’intégration : reprise d’une étape avec versions épinglées après mise à jour du registre.
- Test E2E : conduire cadrage puis spécification, répondre à une question, soumettre une revue et vérifier le blocage avant correction.
- Test de régression : AGT-02, PROF-01 et PROF-02 avec worker occupé, nouvelle révision Git, revue obligatoire rejouée et recommandation motivée.

## Documentation

- Décrire les profils, livrables, conditions de passage et contrat du dossier de transfert.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), sections « Projet technique » et « Profils de conduite », AGT-01, PROF-01 et PROF-02.

## Valeur utilisateur

Le travail logiciel devient inspectable et reprenable sans perdre la révision exacte ni confondre suggestion et étape validée.

## Dépendances

- [Story #054](../054/story.md) — Inspecter et reprendre un workflow à plusieurs branches.

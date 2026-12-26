# Story #066 : Choisir les contrôles avant de relancer un cycle

**Lot :** Outillage projet

## Description

En tant que développeur, je veux savoir quels contrôles lancer après une correction, ce qui bloque encore et combien de temps prend chaque phase. Le coordinateur applique ces décisions localement, sans modifier les piles de qualification en cours.

## Critères d'acceptation

- [ ] C1. Avant la première tâche, inventorier les prérequis par risque et repérer les preuves externes manquantes. Distinguer travail indépendant possible et qualification bloquée. Un risque inconnu impose la couverture complète.
- [ ] C2. Séparer les empreintes des entrées applicatives, de qualité et de suivi. Inclure dépendances, référence, commande, versions, profil et environnement pertinents. Un bilan seul ne périme pas les tests indépendants. Une entrée inconnue interdit toute réutilisation affectée.
- [ ] C3. Planifier les tests rapides avec la relecture indépendante, puis les intégrations ciblées après avis favorable. Réserver la suite complète au candidat figé et relu. Deux demandeurs partagent une exécution par candidat, sans cache de résultats pour la finale. Une correction pertinente invalide la demande précédente. Une preuve absente, périmée ou incomplète ne vaut jamais succès.
- [ ] C4. Comparer les causes stables, preuves nouvelles et actions possibles entre cycles, même après renumérotation ou nouvelle série. Sans progrès, expliquer la pause et la condition de reprise sans nouvel audit identique. Respecter les accords, budgets et contrôles obligatoires.
- [ ] C5. Distinguer durée réelle, attente, reprises, appels, contrôles évités et mesures inconnues par phase, y compris en cas de chevauchement. Comparer le même scénario avant et après. Séparer simulations et mesures observées.
- [ ] C6. Intégrer le plan aux consignes de préparation, de tâche et de reprise. Autoriser seulement les travaux compatibles en parallèle, un auteur par espace. Aucune modification de Jenkins, Docker, Qodana ou des cycles actifs. Aucun GO ni promotion par le planificateur.

## Tests automatisés

Rejouer les changements isolés et mixtes, le rapport incomplet, la correction en relecture, les demandes simultanées, le remplacement du candidat, la cause récurrente et la notification nouvelle. Utiliser des données synthétiques locales sans service partagé.

## Documentation

Documenter la matrice des risques, les commandes, les invalidations, les limites et les mesures dans un guide dédié. [#060](../060/story.md) étendra ces règles aux inspections et #067 aux exécutions réelles après intégration.

## Valeur utilisateur

Éviter de mobiliser une pile de qualification pour une version déjà remplacée et rendre chaque reprise explicable.

## Dépendances

- [Story #057](../057-done/story.md)

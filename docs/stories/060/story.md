# Story #060 : Réduire les validations répétées entre cycles

**Lot :** Outillage projet

## Description

Appliquer le planificateur local de [#066](../066-done/story.md) aux inspections réelles de #058. Les critères communs ci-dessous vérifient son intégration à IntelliJ et Qodana. Réutiliser ses décisions et ses mesures sans créer un second ordonnanceur.

## Critères d'acceptation

- [ ] Séparer les empreintes application (sources, dépendances, configuration de build), qualité (sources, versions, options, profils et référence) et suivi (mandats, journaux, bilans). Un changement administratif ne relance que les contrôles concernés. Une entrée inconnue invalide la réutilisation.
- [ ] Fixer avant le cycle les critères et les contrôles selon le risque. Vérifier liens et cohérence pour les docs, reproduction et correction ciblée pour un défaut, consommateurs pour une refonte, contrats pour une API et scénarios réels pour sécurité, concurrence et CI.
- [ ] Partager entre agents des preuves traçables sans déléguer le jugement indépendant. Exécuter une seule suite complète sans cache de résultats par candidat final figé. Toute modification pertinente ou preuve incomplète impose une nouvelle validation applicable.
- [ ] Isoler les caches JetBrains de référence et du candidat par profil et version. Vérifier la couverture de tous les fichiers attendus et signaler les doublons XML sans masquer de diagnostic.
- [ ] Bloquer sur danger P0 ou exigence manquante ou régression P1. Reporter les améliorations P2 et suggestions P3 dans le backlog. Justifier tout reclassement.
- [ ] Comparer à périmètre constant durées réelles, attente, appels, reprises et contrôles évités à froid et à chaud. Distinguer les appels synthétiques de #057 des gains de temps mesurés.

## Tests automatisés

- Rejouer une matrice de changements isolés et mixtes, un rapport périmé, un XML dupliqué et un profil modifié. Vérifier les invalidations.
- Simuler deux demandeurs et un candidat remplacé. Vérifier une exécution finale par candidat et aucun GO incomplet.

## Documentation

Publier la matrice de risque, les clés, les limites et les mesures avant et après dans le guide du workflow.

## Valeur utilisateur

Obtenir plus vite une décision fiable et comprendre le temps réellement économisé.

## Dépendances

- [Story #057](../057-done/story.md)
- [Story #058](../058-done/story.md)
- [Story #066](../066-done/story.md)

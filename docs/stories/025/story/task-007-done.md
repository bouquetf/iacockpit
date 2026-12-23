# Tâche #007 - Story #025 — Vérifier l’arrêt concurrent de l’adaptateur Jenkins

## Objectif
Reproduire M02 sur la nouvelle CLI. Garantir qu’un arrêt acquitté pendant le démarrage empêche tout nouveau lancement, sans interrompre les autres piles. Ne corriger que les défauts confirmés.

## Contexte
- [Story #025](../story.md), C1, base 8661456 avec ci/ local.
- [Fiche M02](../validation/20261222-1701-8661456/M02.md)
- Constats : M02
- Priorité : P2
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Tâche #006
- Nécessaire pour la tâche #005. Sérialiser les modifications de l’adaptateur.
- Suivre la [conception](../conception.md), la [grille qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Lire [ADR 002](../../../architecture/adr-002-jenkins-local.md), [conception](../conception.md), [qualité](../qualite.md) et [CI-1](../non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. Code, tests, commentaires et commits en anglais. Aucun commit ni renommage par l’auteur. Ne jamais utiliser un environnement personnel.

### Fichiers concernés
ci/ adaptateur, tests et README.md

### Signatures / Structures
Contrat v1, dépôt logique, ref complète, SHA immuable, tentative, parent éventuel. Le pipeline reçoit les métadonnées validées. Préserver la traçabilité du prototype. Les scénarios des anciennes fiches s’appliquent aux composants de remplacement.

### Tests à implémenter
Barrière avant initialisation, arrêt concurrent, absence de nouveau build et reprise explicite.

### Critère de fin - tests verts
À la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, puis python -m ci measure selon le guide. Codes 0 et aucune régression. Isoler les ressources par projet Compose et nettoyer uniquement celles du test. Fournir preuves et limites au relecteur. Clôture par le parent après contrôles.

### Documentation
Expliquer les effets et limites en français dans le guide technique si le périmètre le permet et les transmettre à story-docs. Aucun changement de documentation fonctionnelle avant GO.

# Tâche #006 - Story #025 — Basculer les admissions sur Jenkins et borner les sondes

## Objectif
Remplacer le moteur Python et ses sondes par un adaptateur Git en lecture seule vers les jobs de 008. Conserver le registre d’admission idempotent, la relance liée et la réconciliation. Sauvegarder le prototype hors des sources actives. Préserver la base v3 hors exécution. Jenkins est le seul ordonnanceur. Traiter B03 avec le délai du pipeline, y compris si un agent disparaît.

## Contexte
- [Story #025](../story.md), C3 et C4, base 8661456 avec ci/ local.
- [Fiche B03](../validation/20261222-1701-8661456/B03.md)
- Constats : B03
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Tâche #003, Tâche #008
- Nécessaire pour les tâches #007 et #005.
- Suivre la [conception](../conception.md), la [grille qualité](../qualite.md) et [CI-1](../non-fonctionnel.md).

## Prompt
Lire [ADR 002](../../../architecture/adr-002-jenkins-local.md), [conception](../conception.md), [qualité](../qualite.md) et [CI-1](../non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. Code, tests, commentaires et commits en anglais. Aucun commit ni renommage par l’auteur. Ne jamais utiliser un environnement personnel.

### Fichiers concernés
ci/ hors configuration du cluster, tests et guide inclus. Ajuster le pipeline de confiance si nécessaire.

### Signatures / Structures
Contrat v1, dépôt logique, ref complète, SHA immuable, tentative, parent éventuel. Le pipeline reçoit les métadonnées validées. Préserver la traçabilité du prototype. Les scénarios des anciennes fiches s’appliquent aux composants de remplacement.

### Tests à implémenter
Tester deux SHA, doublons, refus avant agent, perte de réponse, reprise, relance et délai accéléré en cas de perte d’agent. Mesurer CI-1 sur Jenkins.

### Critère de fin - tests verts
À la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, puis python -m ci measure selon le guide mis à jour. Codes 0 et aucune régression. Isoler les ressources par projet Compose et nettoyer uniquement celles du test. Fournir preuves et limites au relecteur. Clôture par le parent après contrôles.

### Documentation
Expliquer les effets et limites en français dans le guide technique si le périmètre le permet et les transmettre à story-docs. Aucun changement de documentation fonctionnelle avant GO.

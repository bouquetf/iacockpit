# Tâche #003 - Story #034 : Faire valider le rendu de Local chat sur la liste vide

## Objectif

Rendu décidé et revu, quatre comparaisons et parcours Playwright réussis en exécution normale sans option de renouvellement.

## Contexte

- NFR: NFR-E-001 NFR-E-007 NFR-Q-009
- [Story 034](../story.md), C1–C2, suite Chromium W7, tâche 001 terminée
- [Fiche UI01](../validation/2026-12-27-1332-7fba426/UI01.md)
- Constats : UI01
- Priorité : P1
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Aligné sur : [protocole](../non-fonctionnel.md) et [qualité](../qualite.md)

## Prompt

Après mandat explicite, lire AGENTS.md et CONTRIBUTING.md. Travailler en anglais pour le code, les tests et les commentaires avec JDK 25. Aucun commit ni publication. Confirmer le constat sur le candidat avant toute modification. Si le défaut a disparu, transmettre la preuve sans changement inutile.

Les quatre assertions toHaveScreenshot échouent à 320, 390, 768 et 1440 px, 347 pixels par image. Les différences correspondent au nouveau résumé Local chat sous le contenu principal. La liste est simulée vide. Le parcours de dialogue au clavier passe. Le test visuel est en échec sans défaut d'ergonomie démontré. Comparer les images expected, actual et diff sous build/validation/iac-ui-423f351058dc/artifacts/ui-project-list-at-*-chromium.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| web/src/App.tsx:34, web/src/components/LocalChat.tsx, web/tests/e2e/ui.test.ts:43–54 et web/tests/e2e/visual/projects-*.png | Examiner avant arbitrage | Faire valider le rendu de Local chat sur la liste vide |

### Signatures / Structures

App rend <LocalChat /> après le projet ou l'invitation à en choisir un. Le composant expose un résumé Local chat et un champ Message to the local model. Présenter les quatre comparaisons à la revue humaine. Sans approbation explicite ne remplacer aucune référence, arrêter la mutation et signaler la décision manquante. Si le rendu est refusé, traiter seulement les écarts confirmés après accord.

### Tests à implémenter

Rejouer les quatre largeurs sur liste vide simulée. Contrôler le résumé, la largeur utile et les interactions par clavier. Conserver les assertions complètes et les tests de brouillon après refus et panne. Ne jamais masquer le dialogue ni relâcher les tolérances pour faire passer les tests.

### Critère de fin - tests verts

Depuis la racine sur données synthétiques et services jetables, sans accès au runner partagé, exécuter powershell.exe -NoProfile -File web/scripts/validate-ui.ps1. Exiger code 0 sans suppression ni désactivation de tests. Consigner le rapport, les compteurs avant/après et les limites. Renommage en task-003-done.md réservé au coordinateur après validation indépendante.

### Documentation

Restituer les preuves au suivi du cycle pour la revue. Aucun changement de contrat API. Réserver la documentation fonctionnelle au workflow de livraison.

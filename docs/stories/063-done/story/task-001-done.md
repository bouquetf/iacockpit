# Tâche #001 — Story #063 — Consulter les tests et les métriques de chaque build dans Jenkins

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : story_relecture
- Priorité : P1

## Prompt
Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

Réaliser le parcours complet des critères C1 à C6 dans leur ordre, y compris les refus et les états absents. Préserver les contrats existants. Ajouter des tests automatisés positifs et négatifs aux frontières et un scénario reproductible de bout en bout sur environnement jetable. Ne jamais utiliser les services personnels.

Fichiers concernés uniquement pour ce périmètre — ci, web/package.json, web/package-lock.json, web/vite.config.ts, web/playwright.config.ts, build.gradle.kts, gradle.

## Critère de fin — tests verts
Sur Jenkins jetable comparer deux builds puis changer de profil, branche et tentative. Vérifier totaux, erreurs, ignorés, doublons, zéro et absence, interruption et métadonnées seules. Ouvrir un échec après nettoyage. Contrôler HTML, secret témoin et verdict inchangé.
Exécuter les contrôles rapides python -B -m unittest discover -s ci -t . -p "test*report*.py" et python -B tools/workflow.py --story 063. Exiger code zéro sans test désactivé. L’intégration isolée suit la relecture. Fournir chemins des preuves et limites au coordinateur, seul responsable du renommage après revue et tests verts.

- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011

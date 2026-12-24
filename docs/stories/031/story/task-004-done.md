# Tâche #004 - Story #031 : Réinspecter le candidat complet après correction

## Objectif
Attester la couverture et l’absence de régression statique après les trois corrections. Inspection seule, sans modifier produit, tests, profil ou paramètres IDE ni fermer une instance.

## Contexte
- Story #031 : [C1 à C3](../story.md), [conception](../conception.md), [qualité](../qualite.md)
- Dépend de : Tâche #008, Tâche #009, Tâche #010
- Constats : B02
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Fiche : [B02](../validation/2026-12-24-1431-ea3d284/B02.md)

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Appliquer regressions-v1 du cycle 004 sur ea3d284 et tout l’état local. Vérifier les empreintes des fichiers présents avec Get-FileHash -Algorithm SHA256 et le profil avec git show HEAD:.idea/inspectionProfiles/Project_Default.xml. Isoler les changements IDE locaux et les pièces de suivi. Actualiser toute preuve affectée par une évolution du candidat.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| build/validation/031-004-4/coverage.csv et .idea/inspectionProfiles/Project_Default.xml | Lire | Réinspecter le candidat complet après correction |

### Signatures / Structures
Comparer les 38 analyses et le retrait historiques au manifeste actualisé des modules foundation et gateway, de src, web, des scripts, SQL, tests, fixture au chemin injecté, fichiers Gradle et compose.ui.yaml. Inclure les impacts indirects. Confirmer le retrait de gateway/AuthorizationService.java et le contrat gateway.policy.AuthorizationService.isAuthorized(Actor actor, Access target, String operation).

### Tests à implémenter
Aucun ajout de test. Vérifier la fin réelle de web/tests/e2e/gateway.test.ts dont le délai précédent est levé. Rejeter une expiration même avec code 0, un rapport vide sans couverture ou une sévérité inconnue. Distinguer les 14 avertissements ciblés historiquement inchangés des six nouveaux à revérifier.

### Critère de fin - tests verts (obligatoire)
1. À la racine .worktrees/031 sous PowerShell, vérifier `git rev-parse --show-toplevel`, `git rev-parse HEAD`, `git diff --name-status ea3d284`, `git status --short --untracked-files=all` et `.\gradlew.bat --version`. JDK 25 pour SDK, Gradle et inspections.
2. Suivre le [protocole](../../../guides/workflow.md#comparer-les-diagnostics-statiques) avec `python -B tools/diagnostics.py --target ea3d284 --snapshot`. Sur deux copies isolées indexées, utiliser IDEA IU-263.9005.84, Inspect Code, Project Default Git et portée file:*.java sur les sources Gradle, puis couvrir les autres chemins affectés. Vérifier versions, empreintes stables avant et après, XML et couverture nominative. Pour chaque outil, placer deux exports normalisés frais dans build/validation puis lancer `python -B tools/diagnostics.py --target ea3d284 build/validation/reference.json build/validation/candidate.json`.
3. Exiger le code 0 pour chaque comparaison. Zéro new ou worsened même faible sur le périmètre confié. Suspendre si pending ou preuve incomplète. Aucune exclusion, neutralisation, réduction d’assertion ou suppression de test. Après succès et revue indépendante, seul le coordinateur renomme en `task-004-done.md`.

### Documentation
Transmettre au coordinateur les versions, durées, codes, empreintes, classes de diagnostics et rapports expurgés. Signaler à story-docs après GO les garanties observées et limites des preuves sur les droits et le rejeu. Aucun changement de contrat HTTP ni publication ici.

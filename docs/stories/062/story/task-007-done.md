# Tâche #007 - Story #062 : Vérifier la navigation entre suivi et édition des actions

## Objectif
Atteindre Edit Review à 320 px depuis Alpha et B en parcourant les commandes au clavier et terminer les deux scénarios de liaison.

## Contexte
- Priorité : P0
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite
- NFR: NFR-A-001 NFR-A-002 NFR-E-007 NFR-Q-009
- [Story #062](../story.md) C6 et [fiche B05](../validation/2026-12-28-0025-0178e43/B05.md)
- Constats : B05
- Dépend de : Aucune
- Traiter avant la qualification 005. Préserver les travaux de 006.

## Prompt
Sur mandat explicite, lire AGENTS.md et CONTRIBUTING.md. JDK 25, code, tests et commentaires en anglais. Aucun commit ni publication. Examiner les captures et traces de build/validation/iac-ui-4d53761239f0. Le quatrième Tab atteint Story tracking, inséré avant Actions. Vérifier si Tab atteint ensuite Edit Review et si Maj+Tab revient au suivi. Si l’ordre est cohérent, adapter les deux parcours pour vérifier explicitement chaque nouvel arrêt. Si le focus est réellement perdu, documenter la reproduction et corriger uniquement le défaut démontré dans le périmètre autorisé.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/ui.test.ts:515–532 et 796–832 | Modifier | Vérifier les étapes clavier de liaison et de transfert |
| web/src/components/ProjectDetail.tsx:99 et web/src/components/ProjectTracking.tsx | Examiner | Ordre DOM et commande de suivi |
| web/tests/e2e/Tracking.test.ts:8 | Lire | Préserver le suivi ouvert et la révocation |

### Signatures / Structures
Utiliser le helper local keys(...sequence: string[]) et button(name: string) fondé sur getByRole avec nom exact. Examiner les boutons Story tracking et Edit Review en vue projet, panneau fermé.

### Tests à implémenter
Naviguer à 320 × 800 par Tab, Maj+Tab et Entrée depuis Alpha puis dans le cas distinct B. Vérifier le focus visible et le retour, puis chaque résultat métier existant, y compris le conflit concurrent. Refuser les sauts de commande, les boucles et la perte du focus. Conserver les assertions sur Edit Review et le titre. Aucun focus programmatique, clic de substitution, délai accru, test ignoré ou changement de référence visuelle.

### Critère de fin - tests verts
Depuis la racine, exécuter npm.cmd --prefix web run check et npm.cmd --prefix web run lint. Après revue indépendante et réservation du candidat, mutualiser avec 005 une exécution par qa_execution de powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 sur pile jetable. Sorties 0, aucune omission, deux parcours d’action et deux largeurs de suivi verts. Seul le coordinateur peut renommer après validation.

### Documentation
Joindre au reçu du cycle les arrêts observés, traces expurgées, résultats et empreintes. Aucun changement de contrat API.
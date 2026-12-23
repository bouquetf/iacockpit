# Tâche #048 - Story #001 : Vérifier les services et entités Java

## Objectif
Vérifier les services et entités Java et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B15
- Fiche : [B15](../validation/2026-12-20-2006-0aba098/B15.md) — P1
- Responsable : fix_backend
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Caractériser les anciens rejeux dont le corps ou l’identifiant manque, le chargement du planning et les usages par réflexion. Vérifier la sérialisation des erreurs avant retrait de tout membre. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/java/org/jaalon/iacockpit avec core/idempotency/IdempotencyService.java:59, action/Action.java:39 et project/ProjectStatus.java | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
JsonNode.get("id"), @OneToOne(mappedBy = "action") et transitions ProjectStatus.

### Tests à implémenter
Tester le rejeu valide et le refus sans nouvelle écriture du rejeu invalide. Vérifier les transitions interdites et deux requêtes pour 1, 10 et 100 liens.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

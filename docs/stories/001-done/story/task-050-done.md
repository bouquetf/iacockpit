# Tâche #050 - Story #001 : Reconnaître les en-têtes HTTP du contrat

## Objectif
Reconnaître les en-têtes HTTP du contrat et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B17
- Fiche : [B17](../validation/2026-12-20-2006-0aba098/B17.md) — P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Comparer les 79 alertes avec les noms du contrat et les en-têtes du client. Vérifier le dictionnaire HTTP du profil avant tout changement. Conserver les noms publics. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/java/org/jaalon/iacockpit/action/ActionResource.java:54,78,107,136 et tests associés | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
@HeaderParam("Idempotency-Key") String idempotencyKey et @HeaderParam("If-Match") String ifMatch.

### Tests à implémenter
Une faute d’en-tête doit rester détectée sur copie. Vérifier le rejeu identique sans doublon et le rejet 409 pour la même clé avec contenu différent.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Rejouer Inspect Code avec Project Default et vérifier la disparition des diagnostics ciblés, y compris faibles, sans exclusion. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Vérifier le guide docs/guides/gestion-projets-actions.md si le comportement visible évolue. Préserver les audits historiques.

### Exemples d'API
`docs/stories/001/story/task-050-examples.http` sur instance de test isolée avec projet existant et clé de test unique. Reporter l’ETag complet du GET dans projectETag.

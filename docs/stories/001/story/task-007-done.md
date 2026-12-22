# Tâche #007 - Story #001 : Tracer les changements d’action dans la transaction

## Objectif

Permettre de reconstituer les modifications successives dans le journal métier.

## Contexte

- [Story #001](../story.md) · [Fiche M10](../validation/2026-12-20-1110-494158b/M10.md) · P0
- Constats : M10
- Dépend de : Tâche #003
- Responsable : `fix_backend` · Relecture : `qa_metier`
- Alignement sur la tâche #003, la spécification du lot 1 et les conventions de tests du dépôt.
- Constat initial — Deux événements UPDATE ne contiennent que l’UUID sans les valeurs modifiées.

## Prompt

Capturer les valeurs pertinentes avant mutation puis après validation. Conserver acteur, date, objet et opération. Utiliser une représentation stable des champs modifiés sans recopier de texte sensible inutile. Conserver la transaction commune et éviter les entrées sans effet.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `src/main/java/org/jaalon/iacockpit/action/ActionService.java` | Examiner et adapter | ActionService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/audit/AuditService.java` | Examiner et adapter | AuditService.java et son contrat avec les appelants |
| `src/main/java/org/jaalon/iacockpit/audit/AuditLog.java` | Examiner et adapter | AuditLog.java et son contrat avec les appelants |
| `src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java` | Compléter | Vérifier le contrat réel sur PostgreSQL |

### Signatures / Structures

ActionService.patchAction et AuditService.log(action, resource, details). Préserver le stockage audit_log et la lecture des événements historiques.

### Tests à implémenter

Vérifier en SQL deux changements consécutifs de titre et un changement d’état. Contrôler les valeurs avant/après, puis vérifier que conflit, refus, rollback et commande sans changement ne produisent pas de faux succès.

### Critère de fin - tests verts (obligatoire)

Depuis la racine du dépôt sous PowerShell, utiliser uniquement les données de test isolées. Conserver les assertions et les références visuelles existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
```

Exiger un code 0 à chaque étape et vérifier les résultats attendus, sans test désactivé ni régression. Consigner les preuves pour le relecteur. Après validation seulement, renommer `task-007.md` en `task-007-done.md` et `task-007-examples.http` en `task-007-examples-done.http`.

### Documentation

Mettre à jour `docs/guides/gestion-projets-actions.md` pour préciser les champs tracés et les limites de confidentialité.

### Exemples d'API (si applicable)

`docs/stories/001/story/task-007-examples.http` — fournir les variables depuis un environnement HTTP de test isolé. Ne jamais utiliser la base de développement.

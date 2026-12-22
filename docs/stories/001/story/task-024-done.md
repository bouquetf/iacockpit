# Tâche #024 - Story #001 : Départager deux commandes concurrentes sur le même lien

## Objectif
Garantir une seule modification du lien et une réponse explicite au perdant (critères 3 et 5).

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md)
- Constats : M16
- Fiche : [M16](../validation/2026-12-20-1405-494158b/M16.md) · P1 · à confirmer
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune

## Prompt
Commencer par un test de caractérisation avant toute correction. Si le risque est infirmé, restituer les preuves sans changement produit. Les tâches 020 et 022 couvrent déjà les PATCH et la promotion concurrente. Construire sur PostgreSQL isolé deux transactions HTTP avec clés distinctes et même If-Match. Synchroniser les POST après contrôle d’absence, puis les DELETE après lecture du lien présent. Utiliser une barrière bornée, sans temporisation arbitraire. Si un 500 apparaît, traiter uniquement la collision identifiée et relire la version après annulation de la transaction perdante. Préserver droits, idempotence et refus métier existants.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| Sous src/main/java/org/jaalon/iacockpit/action/ ActionResource.java, ActionService.java | Examiner puis corriger si confirmé | Examiner addLink et removeLink puis le flush du parent et du lien. Vérifier la clé composée dans src/main/resources/db/migration/V1.2.0__actions.sql. |
| src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java | Compléter | Automatiser les scénarios ci-dessous sur données isolées. |

### Signatures / Structures
addProjectLink et removeProjectLink reçoivent (UUID actionId, UUID projectId, Long ifMatch, String idempotencyKey, String path) et renvoient IdempotentResult.

### Tests à implémenter
- [ ] Créer A, B et une action principale de A. Pour chaque paire, exiger un 204, un 412 sur révision périmée, aucun 500 et une seule avance de révision. Contrôler ETag et état par GET.
- [ ] Compter un lien après ajout puis zéro après suppression, un audit LINK_ADDED puis un LINK_REMOVED. Rejouer chaque gagnant à l’identique, vérifier le même 204 et ETag sans effet supplémentaire. Conserver les cas de promotion.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exiger un code 0 pour chaque commande avec PostgreSQL Dev Services isolé. Maintenir toutes les assertions existantes.

```powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
```

Joindre preuves avant et après, fichiers concernés et limites. Après validation et relecture indépendante par qa_robustesse, renommer le prompt en `task-024-done.md` et son exemple en `task-024-examples-done.http`. En cas d’échec, laisser la tâche ouverte.

### Documentation
Si nécessaire, documenter le conflit de révision sur liaison dans `docs/guides/gestion-projets-actions.md`. Aligner OpenAPI et le client généré si le contrat change.

### Exemples d'API
`docs/stories/001/story/task-024-examples.http`

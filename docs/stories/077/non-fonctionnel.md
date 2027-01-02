# Vérification locale de la mise à jour IAFlow

La [tâche 001](story/task-001-done.md) couvre les trois [critères de la story](story.md).
Les codes renvoient au [référentiel transversal](../../specification/exigences-non-fonctionnelles.md).

| Critère | Exigences | Vérification et résultat attendu |
| --- | --- | --- |
| CA1 · Catalogue | W1, W5, W7, W8 | Comparer les dix fichiers gérés au verrou. Vérifier `ready` avec `iaflow preflight --json`, zéro changement avec `iaflow update --dry-run` et les dix plans JSON des capacités déclarées. |
| CA2 · Relecture | S6, Q1, Q6, Q9, W5, W7 | [Les tests de gouvernance](../../../tools/test_workflow.py) acceptent les deux lecteurs distincts et refusent la réutilisation de la session de l’auteur, un autre périmètre, un auteur inconnu ou des écritures. Sur une copie temporaire, tester chaque profil absent puis configuré avec `sandbox_mode = "workspace-write"`. Attendre quatre refus et un succès après restauration. |
| CA3 · Carte | S6, W5, W7 | Copier l’exemple du [guide](../../guides/workflow.md#carte-des-stories-et-état-du-dépôt) dans un dossier temporaire vide, sous `.iaflow/dashboard/plan.json`. Vérifier avec `iaflow dashboard status --json` que `Plan` restitue le tableau fourni et que `Stories` reste vide. |

## Contrôles transversaux

- S2, S4 et S6 — Utiliser des exemples synthétiques isolés. Rapprocher la mission, les deux révisions et le résultat. Vérifier qu’aucun secret ni identifiant sensible ne figure dans les rapports ou les journaux, y compris avec un marqueur fictif.
- Q1, Q6 et Q9 — Vérifier les diagnostics Python et les tests de refus. Le [validateur](../../../tools/workflow.py) sépare installation et missions (SOLID), partage la liste des lecteurs (DRY), réutilise le contrôle d’auteur (KISS) et ne crée aucun service d’identité (YAGNI).
- W1 à W5 et W7 à W9 — Contrôler les liens entre source, critères, tâche et résultats. Accepter les assertions suffisantes sans répétition manuelle. Séparer les explorations des obligations, soumettre toute nouvelle exigence à arbitrage et signaler au backlog tout défaut antérieur hors périmètre. Aucun nouveau seuil imposé.
- C6 et C7 — À la [livraison](../../guides/workflow.md#validation-jenkins-avant-fusion), rapprocher cible, source, parents, tentative, build et empreintes. Vérifier le refus de promotion pour toute preuve absente, incohérente ou périmée. Ces contrôles restent à établir sur le candidat final.

## Preuves et limites

Sur `3dded5b`, le catalogue, les dix plans, les refus et la lecture du plan privé ont été vérifiés. Les 266 tests de `tools` ont réussi, y compris les huit tests ciblés. Ces essais vérifient les déclarations de droits. L’isolation effective des sessions doit être confirmée par le client.

Sur le validateur de `3dded5b`, un identifiant d’auteur fictif unique a servi de marqueur dans quatre missions de relecture temporaires. Pour chaque profil, la mission sans écriture a réussi et celle demandant une écriture a été refusée. Aucune des deux sorties du processus (standard ou erreur) ne contenait le marqueur. Ce constat ne couvre pas les journaux Jenkins.

Pour R077-01, le contrôle ciblé sur `3dded5b` traitait la fiche comme historique puis échouait faute de tâche. Après correction, `python -B tools/workflow.py --story 077` valide le plan et rattache 16 exigences à la tâche 001. `iaflow check-nfr` confirme la couverture. Sur copie temporaire, retirer `NFR-W-008` de la tâche seule provoque un refus explicite des deux validateurs. Avant de réutiliser une preuve, comparer les révisions, les fichiers concernés et l’environnement. Refaire les contrôles affectés et tous les contrôles de livraison obligatoires.

Le diff concerne les procédures, les profils et le validateur Python. Aucun changement de parcours produit, de passerelle, de persistance, de module Java ou de pipeline. Les essais UI, de performance et de reprise du produit ne mesurent donc pas cette modification. La qualification Jenkins et la promotion restent distinctes des essais locaux.

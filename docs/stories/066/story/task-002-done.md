# Tâche #002 - Story #066 - Établir la comparaison JetBrains

## Objectif
Établir la couverture et les écarts JetBrains sur le candidat corrigé. Maintenir la pause tant que la preuve manque.

## Contexte
- [Story #066](../story.md), [fiche I01](../validation/2026-12-25-2321-edca17d/I01.md), [plan](../cycles/001/plan.json), [protocole](../../../guides/workflow.md#comparer-les-diagnostics-statiques).
- Constats : I01
- Priorité : P0
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #001, Tâche #003
- Contrôle externe bloqué sous `regressions-v1`. Les réponses vides et le chemin introuvable ne permettent aucun décompte.

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Respecter l’anglais pour le code, les commentaires, les tests et les messages de commit. Limiter le mandat à la collecte et à la revue indépendante. Attendre une intervention autorisée dans un environnement isolé et un candidat stabilisé. Ne fermer aucune instance utilisateur, ne lancer aucune inspection concurrente sur ce poste. Vérifier la racine réelle, l’indexation, le SDK et la JVM Gradle JDK 25, les plugins, les dépendances et le profil versionné. Dans Inspect Code, exporter séparément la copie fidèle de la référence et le candidat sur disque. Ne modifier ni produit, ni tests, ni profil, ni seuil, ni historique.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/validation_plan.py, tools/validation_reservations.py, tools/test_validation_plan.py | Inspecter | Couvrir les scripts entiers et les consommateurs affectés. Attester l’absence des trois scripts à la référence. |
| .idea/inspectionProfiles/Project_Default.xml | Vérifier | Même profil et version d’outil des deux côtés. |
| ../reference.json et ../candidate.json | Produire hors dépôt | Adapter les chemins à un espace isolé. Conserver les originaux et attestations à part. |

### Signatures / Structures
Suivre le protocole JSON UTF-8. Reporter revision et fingerprint propres à chaque état, avec tool, version, profile et scope identiques. Attester complete uniquement après vérification du même périmètre logique, même si findings est vide. Par occurrence, fournir path, rule, symbol, context et severity (weak, warning ou error), sans message brut.

### Tests à implémenter
Vérifier les exports sans ajouter de test produit. Exiger des empreintes stables avant et après collecte et une couverture attestée. Un changement invalide la paire. Toute lacune ou ambiguïté maintient la pause. Distinguer new, worsened, unchanged, improved et resolved à chaque niveau. Seuls new et worsened justifient un mandat correctif distinct.

### Critère de fin - tests verts
Depuis la racine sous Python 3.13.7, vérifier que edca17d est l’unique ancêtre commun avec HEAD.
1. Avant et après collecte, lancer `python -B tools/diagnostics.py --target edca17d --snapshot`.
2. Lancer `python -B tools/diagnostics.py --target edca17d ../reference.json ../candidate.json`.
3. Lancer `python -B tools/validation_summary.py --target edca17d --reports ../reference.json ../candidate.json`.

Exiger tous les codes 0, aucune régression, aucune désactivation et la revue indépendante de la couverture. En cas de régression (1) ou de preuve incomplète (2), conserver la pause et le jeton éventuel, sans relance à preuves inchangées. Seul le coordinateur peut ensuite renommer en task-002-done.md après succès.

### Documentation
Transmettre au coordinateur uniquement le bilan expurgé avec périmètre, révisions, empreintes, profil, versions, décomptes, codes et limites. Aucun changement fonctionnel à publier ni verdict de livraison.

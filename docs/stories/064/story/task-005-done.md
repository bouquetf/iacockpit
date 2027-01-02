# Tâche #005 - Story #064 : Retrouver les ressources après une création interrompue

## Objectif

Récupérer les ressources temporaires après perte de réponse sans supprimer une cible à conserver ni masquer la cause initiale.

## Contexte

- NFR: NFR-C-011 NFR-R-004 NFR-R-005 NFR-S-004 NFR-Q-009
- [Story #064](../story.md), CA3 et CA4, suite de la tâche #001, [fiche B04](../validation/20261230-0043-a9f96ce/B04.md)
- Constats : B04
- Priorité : P1
- Responsable : fix_backend
- Relecture : qa_robustesse
- Dépend de : Aucune
- Exécution en série de 002 à 005 pour les fichiers communs.

## Prompt

Lire `AGENTS.md`, `CONTRIBUTING.md`, la [conception](../conception.md), la [matrice](../qualite.md) et les [seuils](../non-fonctionnel.md). Appliquer JDK 25 pour Java et les inspections. Rédiger code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat de correction, sans commit, publication ni déploiement.

Corréler l’opération et les ressources avant la première création. Inclure la création du volume dans le traitement des interruptions. Après échec, réexaminer l’inventaire même sans identifiant retourné. Vérifier nom, identité, propriété et rattachement avant tout retrait. Retirer uniquement les créations certaines de cet essai, conteneur puis volume. Si la vérification échoue, préserver les ressources incertaines, le diagnostic initial et une indication de reprise sûre sans données sensibles.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `tools/recovery_postgres.py` | Modifier | Encadrer les créations et le nettoyage. |
| `tools/recovery.py` | Modifier | Corréler l’opération et le diagnostic. |
| `tools/recovery_drill.py` | Examiner et adapter si nécessaire | Vérifier la même fenêtre dans `clean_trial(root)`. |
| `tools/test_recovery.py` | Modifier | Caractériser le défaut et couvrir le cas nominal. |
| `tools/test_deploy_local.py` | Vérifier et compléter si nécessaire | Prouver le blocage de la mise à jour sur échec. |
| `docs/guides/deploiement-local.md` | Adapter si nécessaire | Documenter le comportement observable. |

### Signatures / Structures

Suivre `main()`, `diagnostic(error)`, `restore(directory, data, *, keep=False)`, `restored` et `fresh(*, keep=False)`. Préserver la cible après restauration explicite réussie avec `keep=True`, la source et la dernière génération vérifiée. Maintenir l’isolation réseau.

### Tests à implémenter

Dans un double Docker, enregistrer la création puis lever `TimeoutExpired` ou `KeyboardInterrupt` avant réponse, pour le volume puis le conteneur. Comparer les inventaires avant et après nettoyage et exiger zéro résidu propre, sans toucher à une paire étrangère ni à une cible conservée. Simuler une indisponibilité et un échec de retrait, vérifier le refus explicite et le diagnostic corrélé, puis rétablir l’accès et vérifier la reprise. Couvrir le succès temporaire et le succès conservé.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, sous Python 3.13.7 sur Windows, utiliser uniquement des données synthétiques et des doubles, sans service réel. Conserver la preuve du défaut avant correction puis du résultat après correction. Si le défaut est infirmé, transmettre les preuves sans changement produit.
2. Exiger un code 0 sans omission ni régression pour chaque commande après correction.

```powershell
python -B -m unittest discover -s tools -p test_recovery.py
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B tools/workflow.py --story 064
```

3. Relier les assertions et résultats aux critères indiqués. Aucun test désactivé ou supprimé. Réserver au coordinateur la recette isolée et la suite finale de la matrice. Seul le coordinateur renomme le prompt en `task-005-done.md` après validation et relecture indépendante favorable.

### Documentation

Décrire la corrélation des ressources et la reprise sûre après interruption ou indisponibilité dans le [guide technique](../../../guides/deploiement-local.md). Transmettre le résultat observable et les limites à `story-docs` pour un GO confirmé. Aucun changement de contrat HTTP.

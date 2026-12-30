# Tâche #003 - Story #064 : Vérifier le catalogue au premier démarrage

## Objectif

Réserver la dispense de sauvegarde aux premières installations dont le stockage est compatible.

## Contexte

- NFR: NFR-Q-009
- [Story #064](../story.md), CA5, suite de la tâche #001, [fiche B02](../validation/20261230-0043-a9f96ce/B02.md)
- Constats : B02
- Priorité : P1
- Responsable : fix_backend
- Relecture : qa_robustesse
- Dépend de : Aucune
- Exécution en série de 002 à 005 pour les fichiers communs.

## Prompt

Lire `AGENTS.md`, `CONTRIBUTING.md`, la [conception](../conception.md), la [matrice](../qualite.md) et les [seuils](../non-fonctionnel.md). Appliquer JDK 25 pour Java et les inspections. Rédiger code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat de correction, sans commit, publication ni déploiement.

Lorsque l’application manque, vérifier en lecture seule l’existence du volume catalogue désigné par la configuration résolue. Réutiliser la vérification du volume installé s’il existe. Distinguer une absence certaine d’une inspection impossible. Refuser toute incertitude avant la bascule. Ne créer, modifier ni supprimer de volume pendant le contrôle.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `tools/recovery.py` | Modifier | Vérifier le volume avant de dispenser la première capture. |
| `tools/test_recovery.py` | Modifier | Caractériser le défaut et couvrir le cas nominal. |
| `tools/test_deploy_local.py` | Vérifier et compléter si nécessaire | Prouver le blocage de la mise à jour sur échec. |
| `docs/guides/deploiement-local.md` | Adapter si nécessaire | Documenter le comportement observable. |

### Signatures / Structures

Dans `backup(state, db, app, *, release=None)`, après `candidate(config, image)`, appliquer `check_volume(name)` au volume préexistant. Maintenir `store.separate` pour un chemin hôte et `pg.schema(db, first=True)` avant `empty-first-start`. Préserver le refus sans application hors première installation.

### Tests à implémenter

Étendre `test_only_empty_database_allows_missing_app` avec une base vierge et des inspections simulées. Refuser un pilote inconnu, des options non couvertes et une inspection indécidable. Prouver l’absence de remplacement et de mutation du volume. Autoriser la dispense si le volume est absent ou local sans options. Vérifier le refus avec base non vide.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, sous Python 3.13.7 sur Windows, utiliser uniquement des données synthétiques et des doubles, sans service réel. Conserver la preuve du défaut avant correction puis du résultat après correction. Si le défaut est infirmé, transmettre les preuves sans changement produit.
2. Exiger un code 0 sans omission ni régression pour chaque commande après correction.

```powershell
python -B -m unittest discover -s tools -p test_recovery.py
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B tools/workflow.py --story 064
```

3. Relier les assertions et résultats aux critères indiqués. Aucun test désactivé ou supprimé. Réserver au coordinateur la recette isolée et la suite finale de la matrice. Seul le coordinateur renomme le prompt en `task-003-done.md` après validation et relecture indépendante favorable.

### Documentation

Décrire la dispense et les conditions de refus du stockage existant dans le [guide technique](../../../guides/deploiement-local.md). Transmettre le résultat observable et les limites à `story-docs` pour un GO confirmé. Aucun changement de contrat HTTP.

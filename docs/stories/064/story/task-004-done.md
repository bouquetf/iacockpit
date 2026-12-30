# Tâche #004 - Story #064 : Identifier l’image installée par Compose

## Objectif

Sauvegarder la version locale documentée avec une identité vérifiable avant tout remplacement.

## Contexte

- NFR: NFR-Q-009
- [Story #064](../story.md), CA1, suite de la tâche #001, [fiche B03](../validation/20261230-0043-a9f96ce/B03.md)
- Constats : B03
- Priorité : P1
- Responsable : fix_backend
- Relecture : qa_regression
- Dépend de : Aucune
- Exécution en série de 002 à 005 pour les fichiers communs.

## Prompt

Lire `AGENTS.md`, `CONTRIBUTING.md`, la [conception](../conception.md), la [matrice](../qualite.md) et les [seuils](../non-fonctionnel.md). Appliquer JDK 25 pour Java et les inspections. Rédiger code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat de correction, sans commit, publication ni déploiement.

Reproduire l’installation du [guide de construction](../../../functional/030.md) d’après `Dockerfile` et la comparer à l’image promue préparée dans `tools/deploy_local.py`. Distinguer les provenances. Vérifier l’identité immuable de l’image locale sans fabriquer de révision ni d’empreinte de paquet. Si cette identification est impossible, documenter et éprouver une transition sans perte ni remplacement préalable des données. Préserver les contrôles de promotion.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `tools/recovery.py` | Modifier | Identifier la provenance et alimenter le manifeste. |
| `tools/deploy_local.py` | Vérifier et adapter si nécessaire | Préserver la distinction entre image installée et candidate. |
| `tools/test_recovery.py` | Modifier | Caractériser le défaut et couvrir le cas nominal. |
| `tools/test_deploy_local.py` | Vérifier et compléter si nécessaire | Prouver le blocage de la mise à jour sur échec. |
| `docs/guides/deploiement-local.md` | Modifier | Documenter le comportement observable. |

### Signatures / Structures

Suivre `backup(state, db, app, *, release=None)` jusqu’à `application(app)` puis `capture(root, db, app, version)`. Vérifier le champ `application` du manifeste. Pour la provenance promue, maintenir `revision`, `package` et `image` avec les contrôles existants. Une identité promue incohérente ne peut être reclassée automatiquement comme locale.

### Tests à implémenter

Simuler une application saine avec les montages attendus, un identifiant d’image vérifiable et les seules étiquettes Compose. Passer par la sauvegarde sans injecter `VERSION`. Vérifier le manifeste local ou la transition éprouvée, puis le cas promu valide. Refuser une identité invérifiable ou des étiquettes de promotion incohérentes et prouver l’absence de remplacement.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, sous Python 3.13.7 sur Windows, utiliser uniquement des données synthétiques et des doubles, sans service réel. Conserver la preuve du défaut avant correction puis du résultat après correction. Si le défaut est infirmé, transmettre les preuves sans changement produit.
2. Exiger un code 0 sans omission ni régression pour chaque commande après correction.

```powershell
python -B -m unittest discover -s tools -p test_recovery.py
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B tools/workflow.py --story 064
```

3. Relier les assertions et résultats aux critères indiqués. Aucun test désactivé ou supprimé. Réserver au coordinateur la recette isolée et la suite finale de la matrice. Seul le coordinateur renomme le prompt en `task-004-done.md` après validation et relecture indépendante favorable.

### Documentation

Expliquer impérativement les prérequis des deux provenances et la marche à suivre pour une installation existante dans le [guide technique](../../../guides/deploiement-local.md). Transmettre le résultat observable et les limites à `story-docs` pour un GO confirmé. Aucun changement de contrat HTTP.

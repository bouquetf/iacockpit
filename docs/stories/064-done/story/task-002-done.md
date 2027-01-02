# Tâche #002 - Story #064 : Contrôler la persistance effective du candidat

## Objectif

Bloquer le remplacement si la configuration effective ou les migrations livrées dépassent le périmètre récupérable.

## Contexte

- NFR: NFR-Q-009
- [Story #064](../story.md), CA5, suite de la tâche #001, [fiche B01](../validation/20261230-0043-a9f96ce/B01.md)
- Constats : B01
- Priorité : P1
- Responsable : fix_backend
- Relecture : qa_regression
- Dépend de : Aucune
- Exécution en série de 002 à 005 pour les fichiers communs.

## Prompt

Lire `AGENTS.md`, `CONTRIBUTING.md`, la [conception](../conception.md), la [matrice](../qualite.md) et les [seuils](../non-fonctionnel.md). Appliquer JDK 25 pour Java et les inspections. Rédiger code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat de correction, sans commit, publication ni déploiement.

Comparer les déclarations de persistance du paquet et les surcharges résolues avec les sources prises en charge. Examiner les JAR applicatifs et les modules du projet sous `quarkus-app/lib/main` selon `tools/verify_modules.py`. Refuser tout emplacement Flyway, source ou surcharge dont la couverture reste indéterminée. Préserver les contrôles des montages, doublons et sommes.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `tools/recovery.py` | Modifier | Étendre les contrôles de configuration et d’inventaire. |
| `tools/deploy_local.py` | Vérifier et adapter si nécessaire | Transmettre le paquet et la configuration résolue avant remplacement. |
| `tools/test_recovery.py` | Modifier | Caractériser le défaut et couvrir le cas nominal. |
| `tools/test_deploy_local.py` | Vérifier et compléter si nécessaire | Prouver le blocage de la mise à jour sur échec. |
| `docs/guides/deploiement-local.md` | Adapter si nécessaire | Documenter le comportement observable. |

### Signatures / Structures

Suivre `backup(state, db, app, *, release=None)` avec `release = (config, image, package)`. Vérifier `installed(db, app)`, `candidate(config, image)` et `check_package(package)` avant toute dispense ou bascule. Conserver la comparaison exacte avec `pg.MIGRATIONS`.

### Tests à implémenter

Partir de `test_shipped_migrations_must_match_supported_inventory`. Conserver les sept migrations, ajouter `db/extra/V1.7.0__new.sql` et déclarer les deux emplacements dans `application.properties`. Décliner en surcharge, migration de module et source supplémentaire. Vérifier le refus de chaque variante avant remplacement, puis l’acceptation du paquet connu et le rejet d’une somme altérée.

### Critère de fin - tests verts (obligatoire)

1. Depuis la racine, sous Python 3.13.7 sur Windows, utiliser uniquement des données synthétiques et des doubles, sans service réel. Conserver la preuve du défaut avant correction puis du résultat après correction. Si le défaut est infirmé, transmettre les preuves sans changement produit.
2. Exiger un code 0 sans omission ni régression pour chaque commande après correction.

```powershell
python -B -m unittest discover -s tools -p test_recovery.py
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B tools/workflow.py --story 064
```

3. Relier les assertions et résultats aux critères indiqués. Aucun test désactivé ou supprimé. Réserver au coordinateur la recette isolée et la suite finale de la matrice. Seul le coordinateur renomme le prompt en `task-002-done.md` après validation et relecture indépendante favorable.

### Documentation

Préciser les sources couvertes et les motifs de refus dans le [guide technique](../../../guides/deploiement-local.md). Transmettre le résultat observable et les limites à `story-docs` pour un GO confirmé. Aucun changement de contrat HTTP.

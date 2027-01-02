# Tâche #008 - Story #064 : Refuser les manifestes de restauration mal typés

## Objectif

Refuser un manifeste incompatible avec le format 1 avant de créer un volume ou un conteneur, même si la référence correspond aux octets reçus. Préserver la copie vérifiée et permettre la restauration des deux provenances valides.

## Contexte

- NFR: NFR-R-004 NFR-R-005 NFR-S-004 NFR-Q-009
- [Story #064](../story.md), CA1 et CA4, [fiche B05](../validation/20261230-0229-a9f96ce/B05.md), [audit](../validation/20261230-0229-a9f96ce/index.md)
- Constats : B05
- Priorité : P1
- Responsable : fix_backend
- Relecture : qa_robustesse
- Dépend de : Aucune
- La tâche #006 a déjà fourni les [tests de caractérisation](../cycles/003/task-006.md). Sa clôture attend le correctif et sa propre validation. Préserver les prompts existants, dont #006 et #007.

## Prompt

Appliquer AGENTS.md, CONTRIBUTING.md, la [conception](../conception.md) et la [matrice](../qualite.md). Code, commentaires, tests et messages de commit en anglais, guides en français, JDK 25 pour les outils Java. Travailler sur doubles et données synthétiques temporaires uniquement. Aucun accès aux données personnelles, lancement Docker, commit ni publication.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `tools/recovery_store.py` | Modifier | Vérifier les champs obligatoires et leurs types après contrôle de l’empreinte du manifeste. |
| `tools/recovery_postgres.py` | Adapter si nécessaire | Garantir le contrôle du schéma et de la structure de la base avant création de cible. |
| `tools/recovery.py` | Consulter | Aligner la lecture sur les valeurs produites par `application` et `capture` et les diagnostics de `main`. |
| `tools/test_recovery_contracts.py` | Compléter | Conserver les oracles de #006 et couvrir les omissions et la création de cible. |
| `tools/test_recovery.py` | Adapter si nécessaire | Compléter uniquement les données nominales partielles des doubles, notamment la provenance et les instantanés. |

### Signatures / Structures

Suivre `recovery_store.latest(root)` puis `validate(directory, digest)` et `recovery_postgres.restored(directory, data, *, keep=False, operation=None)`. Vérifier le contrat émis par `recovery.capture(root, db, app, version, *, operation=None)` sans modifier le format ni les signatures. Distinguer strictement les types JSON, y compris dans les objets imbriqués. Éviter les égalités Python qui confondent booléens, entiers et flottants et les conversions qui masquent un type invalide.

Contrôler le format entier 1, la génération, la date ISO en UTC, la liste des exclusions et la provenance. Accepter Compose avec `source="compose"` et `image`, ou une promotion avec `revision`, `package` et `image`. Respecter les formats d’identifiants produits par `application(app)`. Vérifier les pièces, le catalogue, la version PostgreSQL textuelle, les migrations et la structure de l’instantané, dont les nombres de lignes entiers. Conserver les contrôles de référence, de droits et d’empreintes ainsi que les comparaisons de la base et du catalogue après restauration puis après redémarrage.

### Tests à implémenter

1. Rejouer avant et après correction `ManifestTests.test_restore_consistency_checks_beyond_the_manifest_digest`. Conserver les huit substitutions isolées avec référence recalculée et les diagnostics de `assert_restore_refused`.

   | Substitution | Diagnostic attendu après `restore failed: ` |
   |---|---|
   | `format` vaut `true` ou `1.0` | `Incompatible generation` |
   | `created` vaut `42`, `application` ou `excluded` devient une chaîne | Préfixe de refus existant et message compréhensible |
   | `catalog["."].directory` vaut `1` | `Changed catalog` |
   | `schema.postgres` vaut l’entier `170001` | `Incompatible schema` |
   | `database.tables.actions.rows` vaut `true` | `Restored database mismatch` |

2. Retirer tour à tour chaque champ obligatoire, notamment `created`, `application` et `excluded`, en recalculant la référence du double. Pour les omissions et les huit types invalides, vérifier le retour 1 de `recovery.main()`, le diagnostic sans marqueur privé ni annonce de succès, l’absence de création de cible et la conservation de la copie, de la référence et du témoin. Contrôler les appels de création pour distinguer un refus précoce d’un nettoyage après création.
3. Vérifier la réussite des restaurations Compose et promue. Garder les refus avec référence inchangée, les écarts après redémarrage et la reprise de A après interruption de B. Préserver les scénarios, les assertions et les étapes effectivement exercées lors de tout ajustement de données.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, sous Windows avec CPython 3.13.7, relever le résultat initial de la première commande puis exiger le code 0 pour les quatre commandes après correction.

```powershell
python -B -m unittest discover -s tools -p test_recovery_contracts.py
python -B -m unittest discover -s tools -p test_recovery.py
python -B -m unittest discover -s tools -p test_deploy_local.py
python -B tools/workflow.py --story 064
```

Consigner dans le reçu les résultats avant et après, les refus sans création, les deux succès et les limites. Aucun test omis, désactivé ou supprimé, aucune assertion affaiblie, aucune régression. Réserver au coordinateur la recette isolée et la suite finale sur candidat admissible. Après preuves et relecture indépendante, faire renommer uniquement ce prompt en `task-008-done.md` par le coordinateur.

### Documentation

Transmettre à `story-docs` pour le [guide fonctionnel](../../../functional/064.md) et le [journal](../../../../CHANGELOG.md) le refus avant création et la limite de l’empreinte, qui ne garantit pas l’origine de la copie. Aucune API concernée.

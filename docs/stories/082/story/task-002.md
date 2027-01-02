# Tâche #002 - Story #082 - Refuser une étiquette historique occupée avant le téléchargement

## Objectif

Éviter le téléchargement de PostgreSQL et la construction inutile du runner
lorsque l’étiquette du témoin #026 existe déjà. Préserver le refus d’une
occupation tardive pour les deux profils.

## Contexte

- NFR: NFR-Q-009
- Constats : M01
- Dépend de : Aucune
- Priorité : P3, facultative
- Responsable : fix_outillage
- Relecteur : qa_statique
- [Story #082](../story.md), CA4, après la tâche #001 terminée.
- [Fiche M01](../validation/2027-01-02-1258-4406f0e/M01.md) et [audit](../validation/2027-01-02-1258-4406f0e/index.md), politique errors-v1.

## Prompt

Attendre un mandat explicite de correction. Suivre AGENTS.md et CONTRIBUTING.md.
Employer l’anglais pour le code, les commentaires, les tests et les messages
de commit, le français pour la restitution et JDK 25 pour tout outil Java.
Conserver les SHA, les étiquettes, la sonde, les contrôles de base et de
couches et les preuves antérieures. Garder un opérateur unique, sans verrou
distribué. Ne solliciter ni moteur Docker réel ni Jenkins.

### Fichiers concernés

| Fichier | Action | Description |
| --- | --- | --- |
| ci/runner/prepare.py | Modifier | Vérifier la disponibilité avant le premier téléchargement historique. |
| ci/test_runner.py | Compléter | Couvrir les deux profils par simulation. |
| ci/README.md | Préciser | Décrire le refus et la réutilisation du témoin. |

### Signatures / Structures

Dans `prepare(profile="historical")`, appeler `require_free_tag(image)` sur
`IMAGES[profile]` avant le `pull` historique. Conserver le contrôle initial
de `current` après validation de `BASE_ID` et le second contrôle commun
juste avant `docker tag`. Maintenir le refus par `ValueError`.

### Tests à implémenter

Simuler les commandes avec `unittest.mock`, isoler `build_context` et
simuler l’écriture du fichier `--iidfile` et les inspections. Vérifier
l’ordre et les arguments pour `prepare()` et `prepare("current")`.

1. Étiquette occupée dès la première recherche. Reproduire avant correction
   la séquence historique `pull`, `build`, refus sans attribution. Après
   correction, exiger un refus sans `pull`, `build` ni `tag` pour chaque profil.
2. Libre puis occupée. Vérifier les deux recherches et le refus après
   construction et inspection, sans attribution.
3. Libre aux deux recherches. Vérifier le téléchargement historique seul,
   le bon `--target`, la construction sans étiquette et une seule attribution
   de `result["Id"]` à l’étiquette du profil après vérification.

### Critère de fin - tests verts (obligatoire)

Depuis la racine avec Python 3.13, lancer `python -B -m unittest ci.test_runner`
avant et après correction puis `python -B -m unittest ci.test_runner ci.test_broker`.
Pour NFR-Q-009, fournir les séquences simulées avant et après, les codes
de sortie et le bilan final sans échec, erreur ni test désactivé ou supprimé.
Faire relire indépendamment par qa_statique. Renommer en `task-002-done.md`
uniquement après validation des trois cas et des tests verts.

### Documentation

Expliquer dans le guide comment comparer l’identifiant immuable du témoin
existant à celui approuvé et réutiliser cette image si les deux correspondent.
En cas de doute, arrêter sans remplacer l’étiquette. Signaler à `story-docs`
le refus anticipé et la limite du double contrôle, qui reste non atomique.
Aucune modification de contrat HTTP.

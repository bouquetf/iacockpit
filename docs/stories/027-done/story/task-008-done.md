# Tâche #008 — Story #027 — Préparer et vérifier une équivalence d’inspection sur le même contenu

## Objectif
Fournir au relecteur une voie d’équivalence reproductible pour le même SHA, sans déduire la couverture d’un nombre de passages IntelliJ. La tâche d’outillage est distincte de la validation des rapports réels D01.

## Contexte
- P0, [D01](../validation/2026-12-26-0014-97325e7/D01.md), [story](../story.md) C5 C6 C7, [qualité](../qualite.md), [mesures](../non-fonctionnel.md) N2.
- Dépend de : Tâche #007
- Nécessaire pour : Tâche #004
- Responsable : fix_outillage
- Relecteur : qa_statique

## Prompt
Lire AGENTS.md et CONTRIBUTING.md, JDK 25, anglais pour le code, commentaires et tests. Pas de publication ni d’approbation fabriquée. Les [témoins 008](../cycles/008/task-004.md) montrent qu’un chemin listé et des fins de règles seules ne suffisent pas. Implémenter un outil local de préparation et de vérification d’une paire d’exports IDE ou équivalents approuvés, compatible avec les contrôles existants. Ne pas modifier le verdict ni les seuils de la promotion.

### Fichiers concernés
tools/inspection_equivalence.py, tools/test_inspection_equivalence.py, docs/guides/workflow.md. Si nécessaire module auxiliaire tools/inspection_inputs.py.

### Signatures / Structures
Proposer une commande Python 3.13 à deux étapes. Préparer automatiquement les inventaires attendus selon ci.review.coverage et les empreintes des deux côtés avec tools.diagnostics.snapshot, y compris --combined. Identifier chaque chemin absent et préparer le dossier de décision sans le déclarer complet. Lier chaque pièce par SHA-256, profil, version, commande, durée, périmètre et côté. Vérifier la stricte partition des chemins entre inspection directe et complément documenté avec justification et référence d’une preuve contrôlée. Pas de chemin supprimé de l’inventaire. Préserver toutes les occurrences de diagnostics, classement Grazie uniquement par correspondance explicite motivée et revue. Signaler les doublons, ne pas les effacer. Refuser les rapports incomplets, périmés et les métadonnées incompatibles. Le condensat approuvé du dossier est fourni séparément, hors candidat, et couvre les deux versions, les preuves et les décisions. Ne pas en générer un en guise d’approbation. Générer des rapports conformes au contrat ci.review.normalized uniquement après vérification. Tracer le lien au dossier approuvé. Ne pas altérer l’ancienne voie native ni les contrôles du paquet.

### Tests à implémenter
Sur données synthétiques, paire valide, nouvelle alerte faible, aggravation, occurrence supplémentaire, absence bilatérale, chemin étranger, justification vide, substitution ou rapport obsolète, mauvais condensat, profil, gravité non reconnue. Vérifier le contrat réel de diagnostics et du lecteur CI, codes 0, 1, 2 sans message privé. Aucun appel réseau, Docker ou navigateur. Documenter les étapes dans le guide en français et la limite de confiance.

### Critère de fin - tests verts
Depuis la racine, python -B -m unittest tools.test_inspection_equivalence tools.test_diagnostics tools.test_validation_summary puis python -B -m unittest discover -s tools, python -B tools/workflow.py et git diff --check. Vérifier la préparation en lecture seule du candidat et le refus sans approbation, sans inspection ni nouvelle qualification. Relecture indépendante obligatoire. Clôturer seulement l’outillage. La décision sur une paire réelle relève de 004.

### Documentation
Consigner commandes, procédures de revue, limites et résultats. Ne jamais présenter une équivalence synthétique comme un accord sur les sources du projet.

# Tâche #002 — Story #058 — Qualifier les inspections locales avant activation

## Objectif
Livrer C2 de la [story](../story.md) avec preuve reproductible.

## Contexte
- NFR: NFR-S-006 NFR-C-008
- Constats : B02
- [Fiche B02](../validation/2026-12-27-1338-7fba426/B02.md) · C2. Qualification suspendue après la reprise déjà consommée. Attendre une solution isolée et un nouveau mandat avant tout essai. Ne pas intervenir en parallèle avec la tâche #004.
- Dépend de : Tâche #001
- Nécessaire pour : Tâche #003
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_robustesse
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Vérifier versions, édition, licence, flux sortants et ressources. Sur poste isolé, comparer Qodana avec Project Default par langage. Documenter les inspections complémentaires obligatoires. Ne publier aucun résultat vers le cloud. Garder la décision en attente si le moteur réel manque.

### Fichiers concernés
tools/qodana_report.py, tools/test_qodana_report.py, configuration locale versionnée et docs/guides/workflow.md. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Normaliser les rapports selon #056 et conserver les preuves brutes hors Git. Associer règle, gravité et couverture. Mesurer à froid et à chaud.

### Tests à implémenter
Jeu témoin sain et défectueux incluant un avertissement faible. Vérifier règle absente, sévérité inconnue, rapport partiel, panne et contrôle IDE complémentaire. Les simulations seules ne qualifient pas le moteur. Rejouer le même exemple JSON que la story voisine, complet puis tronqué.

### Critère de fin - tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 058`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-002-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

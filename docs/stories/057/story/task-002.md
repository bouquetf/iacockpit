# Tâche #002 — Story #057 — Réutiliser exclusivement les preuves complètes

## Objectif
Livrer C2 et C3 de la [story](../story.md) avec preuve reproductible.

## Contexte
- Dépend de : Tâche #001
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_robustesse
- [Conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md) et [exemple de preuve](../../contrat-preuves.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais. Java 25. Indexer localement chaque preuve selon la conception. Vérifier la validité du rapport, la provenance et les dépendances avant chaque réemploi. Après correction, exécuter les contrôles affectés ou incertains. Rendre explicite la frontière du build de confiance.

### Fichiers concernés
tools/validation_evidence.py et tools/test_validation_evidence.py. Limiter les modifications à ces responsabilités. Conserver les changements étrangers et les cycles ouverts.

### Signatures / Structures
Clé v1 par contrôle et manifeste des entrées. Écriture atomique, vérification des empreintes à la lecture. Ne pas modifier le contrat de tools/diagnostics.py.

### Tests à implémenter
Modifier dépendance et profil à SHA constant. Invalider un rapport tronqué, ancien ou altéré. Conserver un contrôle indépendant. Refuser toute promotion locale et vérifier le retour au rejeu complet. Rejouer le même exemple JSON que la story voisine, complet puis tronqué.

### Critère de fin — tests verts
Depuis la racine, exiger un code 0 pour chaque commande et produire les preuves précises des scénarios ci-dessus. Ne supprimer ou désactiver aucun test. Préserver les historiques.

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Contrôle indépendant puis renommage en task-002-done.md par le coordinateur après validation uniquement.

### Documentation
Restituer limites et résultats pour le guide technique. Aucun contrat HTTP concerné. Aucun commit, changement global ou déploiement par l’auteur.

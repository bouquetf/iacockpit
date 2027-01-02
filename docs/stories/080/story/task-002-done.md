# Tâche #002 - Story #080 - Refuser une décision tardive avant la remise

## Objectif

Empêcher l’appel de l’agent dès qu’une décision humaine ou un changement de session intervient pendant la vérification de la dépendance Git.

## Contexte

- NFR: NFR-S-001 NFR-C-007 NFR-Q-009
- [Story 080](../story.md), CA2 et CA4, [conception](../conception.md) et [qualité](../qualite.md).
- [Fiche B01](../validation/20270102-121245-4406f0e/B01.md), priorité P0.
- Constats : B01
- Dépend de : Aucune
- Responsable : `story_realisation`
- Relecture indépendante : `qa_securite`

## Prompt

Après mandat explicite, lire AGENTS.md et CONTRIBUTING.md. Conserver Java 25 et Python 3.13 standard. Écrire code, commentaires, tests et éventuels messages de commit en anglais. Conserver la documentation fonctionnelle en français. Aucune publication, installation ou utilisation de comptes réels. Préserver les travaux existants.

Reproduire B01 avec des doubles puis séparer, si nécessaire, la validation de la session de la lecture de la pointe Git. Après les opérations Git, contrôler l’état IAFlow actuel sans déclencher une nouvelle lecture distante Git. Préserver le lien avec la règle, la preuve et la réservation. En cas d’incertitude, empêcher la remise et conserver la réservation pour rapprochement.

### Fichiers concernés

| Fichier | Action |
|---|---|
| tools/resume_story.py | Vérifier le mandat après la collecte Git pendant la réservation et la remise. |
| tools/test_resume_story.py | Couvrir les dérives de session et le cas stable. |
| tools/test_resume_worker.py | Vérifier les appels effectifs du double d’agent et l’état persistant. |

### Signatures / Structures

Conserver les contrats de `claim(home, path, rule, proof)`, `handoff_scope(home, story, token)`, `evidence(rows, rule)` et le format des preuves. Observer le consommateur `tools/resume_worker.py` via `tick(home, codex)`. La règle de la fixture 079 dépend de 075. L’instantané IAFlow déjà lu ne change pas lorsque la ligne courante est remplacée.

### Tests à implémenter

1. Simuler une décision après l’entrée dans ls-remote au dernier contrôle. Vérifier zéro appel à l’agent, zéro finish et une réservation toujours visible au passage suivant. Vérifier séparément le refus de remise du jeton lors de claim.
2. Varier session arrêtée, cycle ou révision remplacé, attente modifiée et échec de relecture. Exiger le même refus. Préserver les contrôles de révocation et de changement de master.
3. À preuve stable, vérifier une seule remise sur deux passages, sans texte libre du cockpit. Isoler les lectures Git, IAFlow et l’agent avec des doubles et le registre avec un répertoire temporaire.

### Critère de fin - tests verts

Depuis la racine en PowerShell, exécuter `$env:PYTHONPATH=(Resolve-Path tools).Path` puis `python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow` et `python -B tools/workflow.py --story 080`. Exiger les deux codes 0, aucune assertion affaiblie, aucun test désactivé et des compteurs avant/après sur B01. Confier la relecture indépendante avant clôture par le coordinateur. Ne pas lancer le coordinateur réel.

### Documentation

Consigner les résultats et les limites dans le reçu de réalisation. Transmettre à story-docs le refus d’une remise devenue inéligible, la visibilité de la réservation et la nécessité de rapprocher les preuves. Une observation locale ne garantit pas une transaction atomique entre Git et IAFlow.

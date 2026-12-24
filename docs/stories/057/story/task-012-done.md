# Tâche #012 - Story #057 - Supprimer les deux nouveaux diagnostics de 010

## Objectif
Lever B08 pour C3 de la [story](../story.md).

## Contexte
- Dépend de : Tâche #011
- Constats : B08
- [Fiche B08](../validation/20261224-163141-b059660/B08.md) — à corriger
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. JDK 25, Python 3.13.7, code, tests et commentaires en anglais. Deux occurrences new weak sur la paire separate, une PyAttributeOutsideInitInspection et une PyUnresolvedReferencesInspection. Ensemble des identifiants 5bc70bcce9ef87fa32200880f6557606b1bdd44b07d8d69d63642c86dce7a747, 08df2e9ac51cdd650e72eeda517528e2137d9f132fae6c99ee84243b867095c4. Bloquants selon regressions-v1, aucun échec fonctionnel démontré. Après accord, initialiser explicitement le résultat Python dans Sandbox et rendre le type du compteur loop résoluble dans le test. Comparer sous PyCharm 2026.3.2 Project Default avec systèmes séparés, sans suppression ni changement de profil. Aucune délégation, publication, écriture Git ou exécution Jenkins.

### Fichiers concernés
ci/isolation.py:167 Sandbox.prepare(self, config, guard) et ci/test_python_checks.py:44 PythonTests.test_failure_prevents_network_creation. Respecter le périmètre de la fiche.

### Signatures / Structures
Conserver Sandbox.prepare(self, config, guard) et la preuve Python avec tools et loop.

### Tests à implémenter
Zéro new et worsened. Une suite valide passe, une suite incomplète garde ses preuves et interdit la création du réseau. Conserver les assertions sur les compteurs, la sauvegarde et le réseau.

### Critère de fin - tests verts
À la racine, `python -B -m unittest ci.test_python_checks ci.test_broker` doit retourner 0. Vérifier également les deux cas ci-dessus et obtenir la revue indépendante avant clôture par le coordinateur.

### Documentation
Restituer dans le reçu les résultats, limites et décision sans données sensibles. Aucun changement de guide produit.

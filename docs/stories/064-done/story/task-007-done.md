# Tâche #007 - Story #064 : Mesures de capture

## Objectif
Créer une sonde de test autonome, trois tailles synthétiques croissantes bornées dont un historique volumineux, PostgreSQL 17 jetable iac064 hors réseau sans port, catalogue synthétique. Mesurer pic mémoire et attente réelle SQL concurrente durant la capture de production, prouver blocage et reprise, cohérence et nettoyage. Borner temps et ressources. Aucune valeur cible de performance. Coordinateur seul pour exécution Docker après revue et note durable limites.md dans la story, protocole, résultats, volumes, copies en clair, support chiffré, accès, empreintes et provenance, port 8080, stabilité, reprise, bascule, incidents et limites de recette.

## Contexte
- NFR: NFR-R-004 NFR-R-005 NFR-Q-009 NFR-S-004
- [Story #064](../story.md), CA1 à CA5, demande B après 002, alignement sur tools/test_recovery.py et recovery_drill.py
- Dépend de : Aucune
- Responsable : story_realisation
- Relecture : story_relecture

## Prompt
Créer tools/recovery_capture_probe.py uniquement, tests en anglais. Aucun changement produit, aucune assertion affaiblie, données synthétiques uniquement. Documenter les écarts dans le reçu.

### Critère de fin - tests verts
Depuis la racine, `python -B tools/recovery_capture_probe.py` et `python -B -m unittest discover -s tools -p test_recovery.py`. Aucun échec, retrait ni régression. Après revue et preuves, renommer en task-007-done.md. Pas d’API.

# Tâche #005 - Story #035 : Établir la comparaison errors-v1 du candidat figé

## Objectif
Établir la comparaison errors-v1 du candidat figé pour lever le constat Q01 de la tâche 001, qui reste ouverte.

## Contexte
- NFR: NFR-Q-001 NFR-Q-007 NFR-Q-009
- [Story #035](../story.md) C1 à C3, [fiche Q01](../validation/2026-12-27-2149-0178e43/Q01.md)
- Constats : Q01
- Dépend de : Tâche #004
- Responsable : fix_outillage
- Relecteur : qa_statique
- Priorité : P1
- Aligné sur [la conception](../conception.md) et [le protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Travailler sur mandat distinct, JDK 25, code, tests et commentaires en anglais. Aucun commit ni publication. build/inputs-3.json indique frozen=false et proofs vide. Les journaux rapides ne comparent pas les quatre outils à la base. Aucune erreur nouvelle déduite, aucune paire exploitable remise.

Réserver la suite sur l’état final et les exports normalisés selon docs/guides/workflow.md. Utiliser une référence fidèle isolée. Contrôler les empreintes avant et après. Placer les paires dans build/validation/035-final selon les noms ci-dessous. Collecte et revue uniquement, sans modifier les règles. Vérifier en priorité les preuves de la tâche 001 sur le même état. Réutiliser toute mesure valide, sans dupliquer les tests. Aucune panne produit présumée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| docs/stories/035/cycles/001/plan.json:9 et tools/validation_summary.py | Examiner | Localiser le contrôle |
| build/validation/035-final/ | Créer les exports | Établir la comparaison errors-v1 du candidat figé |

### Signatures / Structures
--target, --policy errors-v1 et quatre options --reports référence candidat

### Tests à implémenter
- Build complet et tests web verts, frontières des modules contrôlées. Les quatre paires couvrent la même configuration et aucune erreur nouvelle ou aggravée.
- Ne pas valider une paire périmée ou incomplète. Conserver le jeton et suspendre si attente. Classer séparément les avertissements et les inspections IDE facultatives.

### Critère de fin - tests verts
Depuis la racine avec dépendances prêtes, cible isolée réservée et données synthétiques. Exécuter la synthèse après collecte des quatre paires selon le guide.

```powershell
.\gradlew.bat --offline --max-workers=2 build
npm.cmd --prefix web test
python -B tools/validation_summary.py --policy errors-v1 --target 0178e4379410b3e75679900dbd180ee581db6d3c --reports build/validation/035-final/javac-reference.json build/validation/035-final/javac-candidate.json --reports build/validation/035-final/checkstyle-reference.json build/validation/035-final/checkstyle-candidate.json --reports build/validation/035-final/typescript-reference.json build/validation/035-final/typescript-candidate.json --reports build/validation/035-final/eslint-reference.json build/validation/035-final/eslint-candidate.json
python -B tools/workflow.py --story 035
```

Codes zéro, aucune régression, aucun test supprimé ou désactivé. Transmettre résultats et preuves au relecteur. Renommage en task-005-done.md réservé au coordinateur après validation.

### Documentation
Consigner la preuve expurgée, les durées, l’état vérifié et les limites dans le reçu du prochain cycle. Guide fonctionnel et journal à la livraison validée.

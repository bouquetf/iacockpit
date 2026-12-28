# Tâche #003 - Story #035 : Qualifier les migrations et le redémarrage en pile isolée

## Objectif
Qualifier les migrations et le redémarrage en pile isolée pour lever le constat B02 de la tâche 001, qui reste ouverte.

## Contexte
- NFR: NFR-R-001 NFR-R-005 NFR-S-002 NFR-S-003 NFR-S-006 NFR-S-007 NFR-E-007
- [Story #035](../story.md) C1 à C3, [fiche B02](../validation/2026-12-27-2149-0178e43/B02.md)
- Constats : B02
- Dépend de : Tâche #002
- Responsable : fix_outillage
- Relecteur : qa_statique
- Priorité : P1
- Aligné sur [la conception](../conception.md) et [le protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Travailler sur mandat distinct, JDK 25, code, tests et commentaires en anglais. Aucun commit ni publication. Une tentative dans build/increment035/docker.log termine par app exited (1) pendant up --wait. La cause du processus reste inconnue. Les deux historiques Flyway, la relecture et la confidentialité ne sont pas prouvés.

Rejouer après B01 sur réseau réservé avec dépôt Git synthétique. En cas de nouvel échec, recueillir avant retrait uniquement la cause expurgée et distinguer configuration de sonde et défaut applicatif. Corriger la collecte si nécessaire, renvoyer toute cause produit au spécialiste. Si la sonde passe, conserver la preuve sans changement. Vérifier en priorité les preuves de la tâche 001 sur le même état. Réutiliser toute mesure valide, sans dupliquer les tests. Aucune panne produit présumée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| tools/verify_project_profiles.py:108–116 et compose.yaml:27 | Examiner | Localiser le contrôle |
| tools/verify_project_profiles.py | Compléter seulement si la collecte manque | Qualifier les migrations et le redémarrage en pile isolée |

### Signatures / Structures
verify(directory: Path), verify_history(database, expected), browser(phase)

### Tests à implémenter
- Historique 1.4.0 puis 1.5.0 et base neuve 1.0.0 à 1.5.0. Ancien projet intact et seconde révision présente après redémarrage sans catalogue.
- Refuser le projet tiers, les profils non valides et hors périmètre. Aucun marqueur dans réponses et journaux, un appel témoin par phase et zéro appel imputable au profil.

### Critère de fin - tests verts
Depuis la racine avec dépendances prêtes, cible isolée réservée et données synthétiques.

```powershell
python -B tools/verify_project_profiles.py
python -B tools/workflow.py --story 035
```

Codes zéro, aucune régression, aucun test supprimé ou désactivé. Transmettre résultats et preuves au relecteur. Renommage en task-003-done.md réservé au coordinateur après validation.

### Documentation
Consigner la preuve expurgée, les durées, l’état vérifié et les limites dans le reçu du prochain cycle. Guide fonctionnel et journal à la livraison validée.

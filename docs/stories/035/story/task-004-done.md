# Tâche #004 - Story #035 : Prouver l’usage au clavier et les erreurs des deux formulaires

## Objectif
Prouver l’usage au clavier et les erreurs des deux formulaires pour lever le constat UI01 de la tâche 001, qui reste ouverte.

## Contexte
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-005 NFR-E-006 NFR-E-007 NFR-R-004
- [Story #035](../story.md) C1 et C3, [fiche UI01](../validation/2026-12-27-2149-0178e43/UI01.md)
- Constats : UI01
- Dépend de : Tâche #003
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite
- Priorité : P1
- Aligné sur [la conception](../conception.md) et [le protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Travailler sur mandat distinct, JDK 25, code, tests et commentaires en anglais. Aucun commit ni publication. Aucune session Chromium atteinte. selectOption et focus programmatiques ne démontrent ni ordre Tab ni retour du focus. Axe est appelé avant édition sur form et les résultats incomplets ne sont pas examinés. Les deux tests simulés ne mesurent pas les couleurs.

Sur données synthétiques, compléter les preuves de navigation et de rendu des états absents. Utiliser les rôles et noms accessibles. Conserver la sonde réelle et les références visuelles. En cas de défaut produit, transmettre au parent avant extension du périmètre. Vérifier en priorité les preuves de la tâche 001 sur le même état. Réutiliser toute mesure valide, sans dupliquer les tests. Aucune panne produit présumée.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/profile-restart.mjs:63–84 et web/src/components/ProfileChoice.tsx:28 | Examiner | Localiser le contrôle |
| web/tests/e2e/profile-restart.mjs | Compléter les contrôles absents | Prouver l’usage au clavier et les erreurs des deux formulaires |

### Signatures / Structures
ProfileChoice({ projectId, current, revision, disabled, onChange }), phases write et read

### Tests à implémenter
- À 320 et 1280 px, Tab, flèches, Espace et Entrée permettent choix puis changement confirmé, avec focus visible et retour cohérent. Contraste normal ≥ 4,5:1 et aucune nouvelle violation axe, analyser les cas incomplets.
- Après refus garder nom et choix, signaler le champ et permettre la reprise. Retarder la réponse et constater l’attente et une seule mutation. Contrôler aussi le pointeur et la confirmation absente.

### Critère de fin - tests verts
Depuis la racine avec dépendances prêtes, cible isolée réservée et données synthétiques.

```powershell
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test -- Profile
python -B tools/verify_project_profiles.py
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
python -B tools/workflow.py --story 035
```

Codes zéro, aucune régression, aucun test supprimé ou désactivé. Transmettre résultats et preuves au relecteur. Renommage en task-004-done.md réservé au coordinateur après validation.

### Documentation
Consigner la preuve expurgée, les durées, l’état vérifié et les limites dans le reçu du prochain cycle. Guide fonctionnel et journal à la livraison validée.

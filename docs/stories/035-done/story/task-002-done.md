# Tâche #002 - Story #035 : Rétablir le démarrage Hibernate avec le profil JSON

## Objectif
Rétablir le démarrage Hibernate avec le profil JSON pour lever le constat B01 de la tâche 001, qui reste ouverte.

## Contexte
- NFR: NFR-R-001 NFR-R-002 NFR-R-003 NFR-S-001 NFR-S-004 NFR-Q-009
- [Story #035](../story.md) C1 et C3, [fiche B01](../validation/2026-12-27-2149-0178e43/B01.md)
- Constats : B01
- Dépend de : Aucune
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Priorité : P1
- Aligné sur [la conception](../conception.md) et [le protocole](../non-fonctionnel.md)

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Travailler sur mandat distinct, JDK 25, code, tests et commentaires en anglais. Aucun commit ni publication. Un test sur un échoue avant sa première assertion. Le XML build/test-results/test/TEST-org.jaalon.iacockpit.project.ProjectResourceTest.xml lignes 20–34 identifie la configuration Jackson write-dates-as-timestamps=false et le mappage global JSON de la SessionFactory. Même les projets sans profil dépendent du démarrage.

Reproduire avec ProjectResourceTest sur base jetable. Vérifier les personnalisations Jackson puis isoler le mappage de persistance selon le diagnostic, sans altérer la sérialisation REST, ignorer un avertissement sans justification ni modifier les migrations publiées. Ne pas changer le contrat HTTP.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| workspace/src/main/java/org/jaalon/iacockpit/project/Project.java:19 et src/main/resources/db/migration/V1.5.0__project_profile.sql:1 | Examiner | Localiser le contrôle |
| workspace/src/main/java/org/jaalon/iacockpit/project/Project.java, src/main/resources/application.properties, src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java | Modifier selon diagnostic | Rétablir le démarrage Hibernate avec le profil JSON |

### Signatures / Structures
Project.profile de type ProjectProfile, colonne profile jsonb nullable

### Tests à implémenter
- Démarrage, ancien projet sans profil, écriture et relecture intégrale du SHA et des deux rôles, transaction unique et un audit après rejeu.
- Un profil refusé laisse les données intactes. Un PATCH concurrent perdant reçoit 412. Conserver workflowSelectionUsesProjectPermissionsAndAtomicReplay comme régression.

### Critère de fin - tests verts
Depuis la racine avec dépendances prêtes, cible isolée réservée et données synthétiques.

```powershell
$env:QUARKUS_HTTP_TEST_PORT='0'
.\gradlew.bat --offline -x installWeb --max-workers=2 checkstyleMain checkstyleTest test --tests '*ProjectResourceTest.workflowSelectionUsesProjectPermissionsAndAtomicReplay' --tests '*ProfileTest'
python -B tools/workflow.py --story 035
```

Codes zéro, aucune régression, aucun test supprimé ou désactivé. Transmettre résultats et preuves au relecteur. Renommage en task-002-done.md réservé au coordinateur après validation.

### Documentation
Consigner la preuve expurgée, les durées, l’état vérifié et les limites dans le reçu du prochain cycle. Guide fonctionnel et journal à la livraison validée.

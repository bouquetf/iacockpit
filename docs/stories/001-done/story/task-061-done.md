# Tâche #061 - Story #001 : Aligner la clé du journal sur PostgreSQL

## Objectif
Faire valider audit_log.id par Hibernate en développement et conserver les audits existants et la génération des clés.

## Contexte
- Story #001 : [Projets et actions](../story.md) C4
- Constats : M37
- Fiche : [M37](../validation/20261221-181129-a9341fc/M37.md) - P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Référence a9341fc avec travail local et [seuils du cycle 012](../cycles/012/qualite.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français, les libellés existants et les historiques.

Reproduire le diagnostic de build/validation/host012/dev-after.log:55. Depuis la racine en Java 21, utiliser Docker et deux bases PostgreSQL 17 jetables isolées, une neuve et une copie déjà migrée avec historique synthétique. Pour chacune, configurer les variables QUARKUS_DATASOURCE_JDBC_URL, QUARKUS_DATASOURCE_USERNAME et QUARKUS_DATASOURCE_PASSWORD dans une session dédiée sur boucle locale. Exécuter `.\gradlew.bat quarkusDev` avant puis après correction. Attendre la fin de la validation asynchrone après Flyway, conserver les journaux expurgés et arrêter chaque instance. Si le signal est infirmé, restituer la contre-preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/resources/db/migration/V1.0.0__Initial_Setup.sql | Lire uniquement | Relever la clé SERIAL et sa séquence. |
| src/main/java/org/jaalon/iacockpit/audit/AuditLog.java | Ajuster si confirmé | Limiter le changement au mapping de id. |
| src/test/java/org/jaalon/iacockpit/ | Ajouter ou compléter | Suivre core/db/FlywayMigrationTest.java et les contrôles transactionnels de ActionResourceTest. |

### Signatures / Structures
Comparer `public Long id` (BIGINT) à SERIAL (JDBC INTEGER). Conserver `@GeneratedValue(strategy = GenerationType.IDENTITY)`. Examiner tous les consommateurs et la plage de valeurs avant de privilégier Integer si compatible. Justifier toute nécessité de migration additionnelle par ces résultats. Ne modifier aucune autre colonne, aucune migration appliquée ni le profil de validation. Ne jamais exécuter le DDL suggéré par Hibernate.

### Tests à implémenter
Faire échouer le contrôle sur la divergence initiale puis vérifier la concordance du type JDBC et du mapping sur les deux bases. Insérer et relire plusieurs audits distincts, comparer les anciennes lignes et l'historique Flyway. Provoquer un rollback, vérifier l'absence de ligne partielle puis une nouvelle insertion sans collision, sans exiger une séquence contiguë. Vérifier un seul audit après rejeu identique et aucune mutation supplémentaire après refus.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, `.\gradlew.bat build --warning-mode all` doit sortir à 0, Checkstyle et tests verts sans suppression, désactivation ni régression. Joindre les rapports et la preuve distincte de validation dev sur les deux bases sans erreur de type sur audit_log.id. Signaler séparément tout diagnostic résiduel. Exiger zéro diagnostic ciblé IntelliJ Project Default sans exclusion. Renommer en `task-061-done.md` uniquement après validation complète et relecture indépendante.

### Documentation
Consigner dans le reçu les types observés, la reprise et les limites de capacité. Transmettre à story-docs en fin de story le résultat sur la conservation de l'historique. Contrat HTTP inchangé, aucun exemple requis.
